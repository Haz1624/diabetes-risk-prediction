import streamlit as st

import ui
from prediction import load_artifacts

_, meta = load_artifacts()
test = meta["test"]
cm = test["confusion_matrix"]
cv = meta["cv"]

st.title("How It Works")
st.markdown('<p class="dp-lead">What diabetes is, why early checks matter, and exactly what DiaPredict can '
            "and cannot tell you.</p>", unsafe_allow_html=True)

a, b = st.columns(2, gap="large")
with a:
    with st.container(border=True):
        st.subheader("What is diabetes?")
        st.markdown("Diabetes is a long-term condition in which blood sugar (glucose) stays too high. Either the body "
                    "doesn't make enough **insulin**, the hormone that moves sugar into cells, or it can't use insulin "
                    "properly. Type 2 diabetes is the most common form. It often develops slowly, and many people "
                    "have it for years without knowing.")
with b:
    with st.container(border=True):
        st.subheader("Why early assessment matters")
        st.markdown("Untreated high blood sugar slowly damages the eyes, kidneys, nerves and heart. Found early, "
                    "diabetes can often be managed with diet, exercise and medication, and complications can be "
                    "delayed or prevented. Noticing warning signs is the first step to getting tested.")

st.write("")
with st.container(border=True):
    st.subheader("How the machine learning model works")
    c1, c2, c3 = st.columns(3, gap="medium")
    c1.html(ui.card("1", "Learning from patients", "The model studied 200 patient records, each with 16 answers "
                    "and a confirmed diagnosis, and learned which answer patterns go with diabetes."))
    c2.html(ui.card("2", "Hundreds of decision trees", "A Random Forest builds 500 decision trees. Each one makes "
                    "its own yes/no prediction, and the share of votes for \"diabetes\" becomes your probability."))
    c3.html(ui.card("3", "Tuned for screening", f"Anyone at {test['threshold']:.0%} or above is flagged. This "
                    "low cut-off favours catching diabetes over avoiding false alarms."))
    st.write("")
    st.markdown(f"We compared two models with 50 rounds of cross-validation. The **Random Forest** (AUC "
                f"{cv['random_forest']['roc_auc']:.3f}) beat **Logistic Regression** (AUC "
                f"{cv['logistic_regression']['roc_auc']:.3f}). It was then tested once on {test['rows']} patients it had never seen:")
    s1, s2, s3, s4 = st.columns(4, gap="medium")
    s1.html(ui.stat(f"{test['accuracy']:.0%}", "accuracy"))
    s2.html(ui.stat(f"{test['sensitivity_recall']:.0%}", f"sensitivity · {cm['tp']} of {cm['tp'] + cm['fn']} diabetics caught"))
    s3.html(ui.stat(f"{test['specificity']:.0%}", f"specificity · {cm['tn']} of {cm['tn'] + cm['fp']} non-diabetics cleared"))
    s4.html(ui.stat(f"{test['roc_auc']:.2f}", "ROC-AUC (1.0 = perfect)"))

st.write("")
a, b = st.columns(2, gap="large")
with a:
    with st.container(border=True):
        st.subheader("What data is used")
        st.markdown(
            "- **Source:** UCI Early Stage Diabetes Risk Prediction dataset, collected by questionnaire at "
            "Sylhet Diabetes Hospital, Bangladesh, and approved by a doctor.\n"
            "- **Inputs:** age, gender and 14 yes/no symptoms. No lab values are needed.\n"
            "- **Cleaning:** 269 of the 520 records were exact duplicates and were removed, leaving 251 unique "
            "patients. Without this step, the same patient could appear in both training and testing, and "
            "accuracy would be inflated to 98%.")
with b:
    with st.container(border=True):
        st.subheader("Limitations")
        st.markdown(
            "- **Not a diagnosis.** Only a blood test can confirm diabetes.\n"
            "- **Small, single-hospital sample** (251 patients from one country). Results may not apply equally "
            "to other populations.\n"
            "- **Gender bias in the data.** 90% of women in the dataset had diabetes, compared with 45% of men. "
            "This reflects who visited the hospital, not real-world rates, so the model gives gender more weight "
            "than it should.\n"
            "- **Self-reported answers.** Symptoms are subjective and can have many other causes.\n"
            f"- **It can be wrong.** In testing, {cm['fn']} of {cm['tp'] + cm['fn']} people with diabetes were missed.")

st.write("")
ui.privacy_notice()
st.write("")
ui.disclaimer()
ui.footer()
