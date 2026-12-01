"""Module 2: compare Logistic Regression vs Random Forest with repeated cross-validation,
pick a screening threshold, train the final model, and evaluate once on the untouched test set."""
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, cross_val_predict, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import config


def candidates() -> dict:
    return {
        "logistic_regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "random_forest": RandomForestClassifier(**config.RF_PARAMS),
    }


def load(path):
    df = pd.read_csv(path)
    return df[config.FEATURES], df[config.TARGET]


def compare_models(X, y) -> dict:
    cv = RepeatedStratifiedKFold(n_splits=config.CV_SPLITS, n_repeats=config.CV_REPEATS,
                                 random_state=config.RANDOM_STATE)
    results = {}
    for name, model in candidates().items():
        s = cross_validate(model, X, y, cv=cv, scoring=["roc_auc", "accuracy", "recall", "precision"])
        results[name] = {m: float(np.mean(s[f"test_{m}"])) for m in ["roc_auc", "accuracy", "recall", "precision"]}
        results[name]["roc_auc_std"] = float(np.std(s["test_roc_auc"]))
    return results


def choose_threshold(model, X, y, target_recall=config.TARGET_RECALL) -> float:
    """Highest threshold whose out-of-fold sensitivity is still >= target_recall."""
    cv = StratifiedKFold(n_splits=config.CV_SPLITS, shuffle=True, random_state=config.RANDOM_STATE)
    proba = cross_val_predict(model, X, y, cv=cv, method="predict_proba")[:, 1]
    for t in np.arange(0.90, 0.05, -0.01):
        if recall_score(y, proba >= t) >= target_recall:
            return float(round(t, 2))
    return 0.5


def evaluate(model, X, y, threshold) -> dict:
    proba = model.predict_proba(X)[:, 1]
    pred = (proba >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
    return {
        "rows": int(len(y)), "threshold": threshold,
        "roc_auc": float(roc_auc_score(y, proba)),
        "accuracy": float(accuracy_score(y, pred)),
        "sensitivity_recall": float(recall_score(y, pred)),
        "specificity": float(tn / (tn + fp)),
        "precision": float(precision_score(y, pred)),
        "f1": float(f1_score(y, pred)),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }


def duplicate_leakage_demo() -> dict:
    """Show how much the duplicated raw data inflates a naive random-split score."""
    from sklearn.model_selection import train_test_split
    from data_preparation import load_raw
    # Encode WITHOUT de-duplicating to mimic the naive approach
    naive = load_raw()
    X = pd.DataFrame({"age": naive["Age"], "male": (naive["Gender"] == "Male").astype(int)})
    for raw_col, (clean_col, _) in config.SYMPTOMS.items():
        X[clean_col] = (naive[raw_col] == "Yes").astype(int)
    y = (naive["class"] == "Positive").astype(int)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=config.TEST_SIZE, stratify=y,
                                          random_state=config.RANDOM_STATE)
    m = RandomForestClassifier(**config.RF_PARAMS).fit(Xtr, ytr)
    leaked = int(pd.merge(Xte.assign(t=yte), Xtr.assign(t=ytr).drop_duplicates(), how="inner").shape[0])
    return {"naive_test_accuracy": float(accuracy_score(yte, m.predict(Xte))),
            "test_rows_also_in_train": leaked, "test_rows": int(len(yte))}


def main():
    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    X_train, y_train = load(config.TRAIN_CSV)
    X_test, y_test = load(config.TEST_CSV)

    cv_results = compare_models(X_train, y_train)
    for name, r in cv_results.items():
        print(f"CV {name:20s} AUC {r['roc_auc']:.3f} +/- {r['roc_auc_std']:.3f}  acc {r['accuracy']:.3f}  "
              f"recall {r['recall']:.3f}  precision {r['precision']:.3f}")
    best_name = max(cv_results, key=lambda n: cv_results[n]["roc_auc"])
    model = candidates()[best_name]
    threshold = choose_threshold(model, X_train, y_train)
    model.fit(X_train, y_train)
    test_metrics = evaluate(model, X_test, y_test, threshold)
    leak = duplicate_leakage_demo()

    joblib.dump(model, config.MODEL_PATH)
    meta = {"model": best_name, "threshold": threshold, "features": config.FEATURES,
            "cv": cv_results, "test": test_metrics, "duplicate_leakage_demo": leak}
    config.METADATA_PATH.write_text(json.dumps(meta, indent=2))

    print(f"\nselected: {best_name}, threshold {threshold} (target CV sensitivity >= {config.TARGET_RECALL})")
    t = test_metrics
    print(f"TEST ({t['rows']} patients): AUC {t['roc_auc']:.3f}  acc {t['accuracy']:.3f}  "
          f"sensitivity {t['sensitivity_recall']:.3f}  specificity {t['specificity']:.3f}  "
          f"precision {t['precision']:.3f}  cm {t['confusion_matrix']}")
    print(f"naive split WITH duplicates: acc {leak['naive_test_accuracy']:.3f}, "
          f"{leak['test_rows_also_in_train']}/{leak['test_rows']} test rows also appear in train")


if __name__ == "__main__":
    main()
