# Diabetes Risk Prediction

A symptom-based screening app that estimates the probability of diabetes from age, gender and 14 yes/no
symptoms. No lab tests are needed. It uses a Random Forest and a Streamlit web UI.

> Educational project, not a medical device. Only a blood test can diagnose diabetes.

## Problem statement
Many people are diagnosed with diabetes only after complications appear, and in rural areas lab tests are not
always available. Can simple, self-reported symptoms flag who should get a blood sugar test?

## Dataset
[UCI Early Stage Diabetes Risk Prediction](https://archive.ics.uci.edu/dataset/529/early+stage+diabetes+risk+prediction+dataset):
520 questionnaire records from Sylhet Diabetes Hospital, Bangladesh. It is stored in `data/raw/`.

## Quick start (Windows, Git Bash)
```bash
python -m venv .venv
./.venv/Scripts/python -m pip install -r requirements.txt
./.venv/Scripts/python data_preparation.py       # clean, de-duplicate, split -> data/processed/
./.venv/Scripts/python model_training.py         # compare models, pick threshold -> models/
./.venv/Scripts/python model_interpretation.py   # importance + gender check -> reports/
./.venv/Scripts/python -m pytest -q
./.venv/Scripts/python -m streamlit run streamlit_app.py   # http://localhost:8501
```

## Pipeline
| File | Role |
|---|---|
| `config.py` | Paths, the symptom list with plain-English questions, model settings |
| `data_preparation.py` | Remove duplicates → encode Yes/No as 1/0 → stratified 80/20 split |
| `model_training.py` | Logistic Regression vs Random Forest (5-fold CV × 10 repeats), screening threshold, final test |
| `model_interpretation.py` | Built-in vs permutation importance, with/without-gender comparison |
| `prediction.py` | `predict_risk(age, male, symptoms)`, used by the app |
| `streamlit_app.py` | Symptom checker UI |
| `tests/` | 5 pytest tests |

## Key findings
1. **Duplicate leakage.** 269 of the 520 rows (52%) are exact duplicates. With a naive random split, 72 of the 104 test
   rows also appear in the training data, and accuracy is inflated to **98.1%**. After removing duplicates (251 unique
   patients), the honest test accuracy is **90.2%**.
2. **Model choice.** In cross-validation, Random Forest (AUC 0.972) beat Logistic Regression (AUC 0.959).
3. **Screening threshold.** The threshold is lowered to **0.46** so the model catches at least 95% of diabetics in
   cross-validation. Missing a diabetic costs more than a false alarm.
4. **Test results (51 unseen patients):** ROC-AUC 0.968 · accuracy 90.2% · sensitivity 91.4% · specificity 87.5%
   · confusion matrix TN 14, FP 2, FN 3, TP 32.
5. **What drives predictions:** Polyuria (frequent urination) and Polydipsia (excessive thirst) dominate. These are
   the classic clinical signs of diabetes.
6. **Bias.** Gender is the third most important feature because 90% of women in the data are diabetic, compared with
   45% of men. This is a hospital sampling artifact. Removing gender lowers cross-validated AUC only from 0.972 to 0.962.

## Limitations
- The sample is small (251 patients) and comes from a single hospital in one country, so results may not generalise.
- The test set has only 51 patients, so each misclassified patient moves accuracy by about 2%.
- Symptoms are self-reported, and the data contains no lab values, BMI or family history.
