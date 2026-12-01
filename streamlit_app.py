"""Module 5: Streamlit symptom checker.  Run:  streamlit run streamlit_app.py  ->  http://localhost:8501"""
import json

import streamlit as st

import config
from prediction import load_artifacts, predict_risk

st.set_page_config(page_title="Diabetes Risk Prediction", page_icon="🩺", layout="centered")

st.title("🩺 Diabetes Risk Prediction")
st.caption("Answer a few yes/no questions about symptoms. A Random Forest trained on 251 hospital patients "
           "estimates the likelihood of diabetes. No lab tests needed.")
st.warning("**Educational tool, not a diagnosis.** Only a blood test (HbA1c or fasting glucose) can confirm "
           "diabetes. If you are worried, please see a doctor.", icon="⚠️")

c1, c2 = st.columns(2)
age = c1.number_input("Age", min_value=16, max_value=90, value=40, step=1)
gender = c2.radio("Gender", ["Female", "Male"], horizontal=True)

st.subheader("Symptoms")
symptoms = {}
cols = st.columns(2)
for i, (clean, question) in enumerate(config.SYMPTOMS.values()):
    symptoms[clean] = cols[i % 2].checkbox(question, key=clean)

if st.button("Check my risk", type="primary", width="stretch"):
    r = predict_risk(int(age), gender == "Male", symptoms)
    p = r["probability"]
    st.metric("Estimated probability of diabetes", f"{p:.0%}", help=f"Flag threshold: {r['threshold']:.0%}")
    st.progress(p)
    if r["level"] == "High":
        st.error("**High risk.** Your symptoms closely match diabetic patients in the data. "
                 "Please book a blood sugar test soon.")
    elif r["level"] == "Elevated":
        st.warning("**Elevated risk.** Some symptoms match diabetic patients. Consider a blood sugar test.")
    else:
        st.success("**Low risk** based on these symptoms. Keep up regular health check-ups.")
    n = sum(symptoms.values())
    st.caption(f"{n} symptom{'s' if n != 1 else ''} selected.")

with st.expander("About the model"):
    _, meta = load_artifacts()
    t = meta["test"]
    st.write(f"Tested on {t['rows']} unseen patients: accuracy **{t['accuracy']:.0%}**, "
             f"sensitivity **{t['sensitivity_recall']:.0%}** (diabetics correctly flagged), "
             f"specificity **{t['specificity']:.0%}** (non-diabetics correctly cleared), ROC-AUC {t['roc_auc']:.2f}.")
    st.write("The decision threshold is set low on purpose. For screening, missing a diabetic is worse than a false alarm.")
    st.write("**Known limitation:** in this dataset 90% of women are diabetic compared with 45% of men. That reflects "
             "how the hospital collected patients, not real-world rates, so gender carries more weight than it should.")
    img = config.REPORTS_DIR / "feature_importance.png"
    if img.exists():
        st.image(str(img))
    st.caption("Data: UCI Early Stage Diabetes Risk Prediction (Sylhet Diabetes Hospital, Bangladesh).")
