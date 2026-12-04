import streamlit as st

import ui
from prediction import load_artifacts

_, meta = load_artifacts()
test = meta["test"]

left, right = st.columns([1.35, 1], gap="large", vertical_alignment="center")
with left:
    st.html('<div class="dp-hero"><div class="dp-eyebrow">Diabetes risk screening</div>'
            "<h1>Understand Your Diabetes Risk</h1>"
            '<p class="dp-lead">Answer 16 short questions about your age and everyday symptoms. In about two minutes, '
            "DiaPredict estimates how closely your answers match patterns seen in people with diabetes, and "
            "whether it would be worth asking a doctor for a blood sugar test.</p></div>")
    b1, b2, _ = st.columns([1.5, 1, 0.6])
    if b1.button("Start Risk Assessment", type="primary", icon=":material/arrow_forward:", width="stretch"):
        st.switch_page("app_pages/assessment.py")
    if b2.button("How it works", width="stretch"):
        st.switch_page("app_pages/about.py")
    st.caption("No lab tests or sign-up needed · Free · Takes about 2 minutes")

with right:
    st.html(f"""
    <div class="dp-panel dp-hero-panel">
      <div class="dp-eyebrow" style="margin-bottom:0.9rem">Model performance on unseen patients</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:1.1rem">
        <div><div class="dp-stat">{test['sensitivity_recall']:.0%}</div>
             <div class="dp-stat-label">of people with diabetes correctly flagged</div></div>
        <div><div class="dp-stat">{test['specificity']:.0%}</div>
             <div class="dp-stat-label">of people without diabetes correctly cleared</div></div>
        <div><div class="dp-stat">{test['accuracy']:.0%}</div>
             <div class="dp-stat-label">overall accuracy</div></div>
        <div><div class="dp-stat">{test['rows']}</div>
             <div class="dp-stat-label">test patients the model never saw in training</div></div>
      </div>
      <p class="dp-muted" style="margin:1rem 0 0 0">Measured on a held-out group from one hospital. Real-world results may differ.</p>
    </div>""")

st.write("")
st.subheader("How the assessment works")
c1, c2, c3 = st.columns(3, gap="medium")
c1.html(ui.card("1", "Answer the questions", "Tell us your age and gender, and answer yes or no to 14 common "
                "symptoms such as frequent urination, thirst or blurred vision."))
c2.html(ui.card("2", "Get your estimate", "A machine learning model compares your answers with 251 real patient "
                "records and estimates your likelihood of diabetes."))
c3.html(ui.card("3", "Know your next step", "See which answers influenced the result most, and whether a "
                "blood sugar test with a doctor is recommended."))

st.write("")
st.subheader("How the prediction works")
a, b = st.columns([1.2, 1], gap="large")
with a:
    st.markdown(
        "DiaPredict uses a **Random Forest**, a model made of hundreds of decision trees. Each tree learns simple "
        "rules from past patients, such as *\"frequent urination and excessive thirst together often mean diabetes\"*, "
        "and the trees vote. The share of trees voting \"diabetes\" becomes your estimated probability.\n\n"
        "The model was trained on questionnaire records from a diabetes hospital in Bangladesh, where every patient's "
        "diagnosis was confirmed by a doctor. It is tuned for **screening**: it would rather raise a false alarm "
        "than miss someone who has diabetes.")
with b:
    st.html('<div class="dp-card"><h4 style="margin-top:0">The strongest warning signs</h4>'
            '<p>In the data, two symptoms matter most:</p>'
            '<ul style="color:#5B6B7F;font-size:0.93rem;margin:0.5rem 0 0 0;padding-left:1.1rem">'
            "<li><b>Frequent urination</b> (polyuria)</li><li><b>Excessive thirst</b> (polydipsia)</li></ul>"
            '<p style="margin-top:0.6rem">These are also the classic early signs doctors look for.</p></div>')

st.write("")
ui.disclaimer()
ui.footer()
