"""Module 3: which symptoms drive predictions? Built-in vs permutation importance,
plus a check on how much the model relies on gender (a sampling bias in this dataset)."""
import json

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score

import config
from model_training import load


def importance_table(model, X, y) -> pd.DataFrame:
    perm = permutation_importance(model, X, y, scoring="roc_auc", n_repeats=30,
                                  random_state=config.RANDOM_STATE, n_jobs=-1)
    t = pd.DataFrame({"feature": X.columns, "builtin_importance": model.feature_importances_,
                      "permutation_importance": perm.importances_mean, "permutation_std": perm.importances_std})
    return t.sort_values("permutation_importance", ascending=False).reset_index(drop=True)


def gender_ablation(X, y) -> dict:
    """CV ROC-AUC with vs without the gender feature."""
    cv = RepeatedStratifiedKFold(n_splits=config.CV_SPLITS, n_repeats=config.CV_REPEATS,
                                 random_state=config.RANDOM_STATE)
    rf = RandomForestClassifier(**config.RF_PARAMS)
    with_g = cross_val_score(rf, X, y, cv=cv, scoring="roc_auc")
    without_g = cross_val_score(rf, X.drop(columns="male"), y, cv=cv, scoring="roc_auc")
    return {"cv_auc_with_gender": float(np.mean(with_g)), "cv_auc_without_gender": float(np.mean(without_g))}


def plot(t: pd.DataFrame, path):
    t = t.iloc[::-1]
    fig, ax = plt.subplots(1, 2, figsize=(12, 6), sharey=True)
    ax[0].barh(t["feature"], t["builtin_importance"], color="#4C72B0")
    ax[0].set_title("Built-in (impurity)")
    ax[1].barh(t["feature"], t["permutation_importance"], xerr=t["permutation_std"], color="#DD8452")
    ax[1].set_title("Permutation (drop in test ROC-AUC)")
    fig.suptitle("What drives the diabetes risk prediction?")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main():
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    model = joblib.load(config.MODEL_PATH)
    X_test, y_test = load(config.TEST_CSV)
    table = importance_table(model, X_test, y_test)
    table.to_csv(config.REPORTS_DIR / "feature_importance.csv", index=False)
    plot(table, config.REPORTS_DIR / "feature_importance.png")
    X_train, y_train = load(config.TRAIN_CSV)
    ablation = gender_ablation(X_train, y_train)
    (config.REPORTS_DIR / "gender_ablation.json").write_text(json.dumps(ablation, indent=2))
    print(table.round(4).to_string(index=False))
    print(f"\nCV AUC with gender {ablation['cv_auc_with_gender']:.3f} | "
          f"without gender {ablation['cv_auc_without_gender']:.3f}")


if __name__ == "__main__":
    main()
