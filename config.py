"""Central configuration: paths, feature definitions, model settings."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW_CSV = ROOT / "data" / "raw" / "diabetes_data_upload.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
TRAIN_CSV = PROCESSED_DIR / "train.csv"
TEST_CSV = PROCESSED_DIR / "test.csv"
MODELS_DIR = ROOT / "models"
REPORTS_DIR = ROOT / "reports"
MODEL_PATH = MODELS_DIR / "model.joblib"
METADATA_PATH = MODELS_DIR / "model_metadata.json"

TARGET = "diabetes"

# Raw column name -> clean snake_case name, plus a plain-English question for the UI
SYMPTOMS = {
    "Polyuria": ("polyuria", "Urinating much more often than usual?"),
    "Polydipsia": ("polydipsia", "Feeling excessively thirsty?"),
    "sudden weight loss": ("sudden_weight_loss", "Sudden, unexplained weight loss?"),
    "weakness": ("weakness", "General weakness or fatigue?"),
    "Polyphagia": ("polyphagia", "Feeling excessively hungry?"),
    "Genital thrush": ("genital_thrush", "Genital thrush (yeast infection)?"),
    "visual blurring": ("visual_blurring", "Blurred vision?"),
    "Itching": ("itching", "Persistent itching?"),
    "Irritability": ("irritability", "Unusual irritability?"),
    "delayed healing": ("delayed_healing", "Cuts or wounds healing slowly?"),
    "partial paresis": ("partial_paresis", "Muscle weakness in part of the body?"),
    "muscle stiffness": ("muscle_stiffness", "Muscle stiffness?"),
    "Alopecia": ("alopecia", "Hair loss?"),
    "Obesity": ("obesity", "Obesity (BMI 30 or above)?"),
}
FEATURES = ["age", "male"] + [clean for clean, _ in SYMPTOMS.values()]

RANDOM_STATE = 42
TEST_SIZE = 0.2
CV_SPLITS = 5
CV_REPEATS = 10

# Screening tool: missing a diabetic (false negative) is worse than a false alarm,
# so the decision threshold is chosen to reach at least this sensitivity in cross-validation.
TARGET_RECALL = 0.95

RF_PARAMS = {"n_estimators": 500, "min_samples_leaf": 2, "random_state": RANDOM_STATE, "n_jobs": -1}
