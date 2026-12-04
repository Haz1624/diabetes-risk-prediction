"""Module 4: reusable prediction function used by the app and tests."""
import json
from functools import lru_cache

import joblib
import pandas as pd

import config


@lru_cache(maxsize=1)
def load_artifacts():
    return joblib.load(config.MODEL_PATH), json.loads(config.METADATA_PATH.read_text())


def risk_level(p: float, threshold: float) -> str:
    if p >= 0.8:
        return "High"
    if p >= threshold:
        return "Elevated"
    return "Low"


def predict_risk(age: int, male: bool, symptoms: dict[str, bool]) -> dict:
    """symptoms: clean symptom name -> True/False. Missing symptoms count as 'No'."""
    unknown = set(symptoms) - set(config.FEATURES)
    if unknown:
        raise ValueError(f"Unknown symptoms: {sorted(unknown)}")
    if not 1 <= age <= 120:
        raise ValueError("Age must be between 1 and 120.")
    model, meta = load_artifacts()
    row = {"age": age, "male": int(male)}
    row.update({clean: int(bool(symptoms.get(clean, False))) for clean, _ in config.SYMPTOMS.values()})
    p = float(model.predict_proba(pd.DataFrame([row])[config.FEATURES])[0, 1])
    return {"probability": p, "threshold": meta["threshold"], "at_risk": p >= meta["threshold"],
            "level": risk_level(p, meta["threshold"])}


SHORT_LABELS = {
    "polyuria": "Frequent urination",
    "polydipsia": "Excessive thirst",
    "sudden_weight_loss": "Sudden weight loss",
    "weakness": "Weakness or fatigue",
    "polyphagia": "Excessive hunger",
    "genital_thrush": "Genital thrush",
    "visual_blurring": "Blurred vision",
    "itching": "Persistent itching",
    "irritability": "Irritability",
    "delayed_healing": "Slow wound healing",
    "partial_paresis": "Partial muscle weakness",
    "muscle_stiffness": "Muscle stiffness",
    "alopecia": "Hair loss",
    "obesity": "Obesity",
}


def explain_factors(age: int, male: bool, symptoms: dict[str, bool]) -> list[dict]:
    """How much each reported symptom moves this person's estimate.

    For every symptom answered 'Yes', re-run the model with that one symptom set to 'No';
    the difference (in percentage points) is its effect. Sorted largest first.
    """
    base = predict_risk(age, male, symptoms)["probability"]
    effects = []
    for name, present in symptoms.items():
        if not present:
            continue
        without = predict_risk(age, male, {**symptoms, name: False})["probability"]
        effects.append({"symptom": name, "label": SHORT_LABELS[name], "effect": base - without})
    return sorted(effects, key=lambda e: e["effect"], reverse=True)


@lru_cache(maxsize=1)
def symptom_prevalence() -> pd.DataFrame:
    """Share of diabetic vs non-diabetic patients in the dataset who reported each symptom."""
    df = pd.concat([pd.read_csv(config.TRAIN_CSV), pd.read_csv(config.TEST_CSV)])
    rows = []
    for clean, _ in config.SYMPTOMS.values():
        rows.append({
            "symptom": clean,
            "label": SHORT_LABELS[clean],
            "diabetic": float(df.loc[df[config.TARGET] == 1, clean].mean()),
            "not_diabetic": float(df.loc[df[config.TARGET] == 0, clean].mean()),
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    print(predict_risk(45, True, {"polyuria": True, "polydipsia": True}))
    print(predict_risk(30, True, {}))
