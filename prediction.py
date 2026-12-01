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


if __name__ == "__main__":
    print(predict_risk(45, True, {"polyuria": True, "polydipsia": True}))
    print(predict_risk(30, True, {}))
