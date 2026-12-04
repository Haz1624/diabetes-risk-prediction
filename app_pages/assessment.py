import time

import streamlit as st

import config
import ui
from prediction import predict_risk

# Grouped for readability; tooltips explain the medical term behind each question
GROUPS = {
    "Common early signs": ["Polyuria", "Polydipsia", "Polyphagia", "sudden weight loss", "weakness", "Obesity"],
    "Other symptoms": ["visual blurring", "Itching", "delayed healing", "Genital thrush", "Irritability",
                       "partial paresis", "muscle stiffness", "Alopecia"],
}
TOOLTIPS = {
    "Polyuria": "Medical term: polyuria. Needing to pass urine more often than usual, including at night.",
    "Polydipsia": "Medical term: polydipsia. A strong thirst that doesn't go away after drinking.",
    "Polyphagia": "Medical term: polyphagia. Feeling hungry even shortly after eating.",
    "sudden weight loss": "Losing weight without trying to, e.g. through diet or exercise.",
    "weakness": "Feeling unusually tired or weak most days.",
    "Obesity": "Body Mass Index (BMI) of 30 or more. BMI = weight (kg) ÷ height (m)².",
    "visual blurring": "Vision that has become blurry or harder to focus.",
    "Itching": "Itchy skin that keeps coming back.",
    "delayed healing": "Cuts, sores or bruises that take longer than usual to heal.",
    "Genital thrush": "A yeast infection in the genital area.",
    "Irritability": "Feeling more easily annoyed or moody than usual.",
    "partial paresis": "Medical term: partial paresis. Weakness in a group of muscles, e.g. in one leg.",
    "muscle stiffness": "Muscles that feel stiff or tight.",
    "Alopecia": "Medical term: alopecia. Noticeable hair loss.",
}

st.html('<div class="dp-eyebrow">Step 1 of 2</div>')
st.title("Diabetes Risk Assessment")
st.markdown('<p class="dp-lead">Answer every question as accurately as you can. '
            "Think about how you have felt over the last few weeks.</p>", unsafe_allow_html=True)
ui.privacy_notice()
st.write("")

with st.form("assessment", border=False):
    with st.container(border=True):
        st.subheader("Personal information")
        c1, c2 = st.columns(2, gap="large")
        age = c1.number_input("Age (years)", min_value=16, max_value=90, value=None, step=1, placeholder="e.g. 45",
                              help="The model was trained on people aged 16 to 90.")
        gender = c2.radio("Gender", ["Female", "Male"], index=None, horizontal=True,
                          help="Used by the model because symptom patterns differed between men and women in the data.")

    answers = {}
    for group, cols in GROUPS.items():
        with st.container(border=True):
            st.subheader(group)
            grid = st.columns(2, gap="large")
            for i, raw in enumerate(cols):
                clean, question = config.SYMPTOMS[raw]
                answers[clean] = grid[i % 2].radio(question, ["Yes", "No"], index=None, horizontal=True,
                                                   key=f"q_{clean}", help=TOOLTIPS[raw])

    st.write("")
    submitted = st.form_submit_button("See my results", type="primary", icon=":material/arrow_forward:")

if submitted:
    missing = []
    if age is None:
        missing.append("Age")
    if gender is None:
        missing.append("Gender")
    missing += [config.SYMPTOMS[raw][1] for g in GROUPS.values() for raw in g if answers[config.SYMPTOMS[raw][0]] is None]
    if missing:
        st.error(f"Please answer all questions before continuing. {len(missing)} still need an answer: "
                 + ", ".join(m.rstrip("?") for m in missing[:4]) + ("…" if len(missing) > 4 else "."),
                 icon=":material/error:")
    else:
        symptoms = {k: v == "Yes" for k, v in answers.items()}
        try:
            with st.spinner("Analysing your answers…"):
                result = predict_risk(int(age), gender == "Male", symptoms)
                time.sleep(0.6)  # brief pause so the loading state is visible
        except Exception as exc:
            st.error(f"Sorry, we couldn't calculate your result. Please try again. ({exc})", icon=":material/error:")
        else:
            ui.add_to_history({"age": int(age), "gender": gender, "symptoms": symptoms, **result})
            st.switch_page("app_pages/results.py")

ui.footer()
