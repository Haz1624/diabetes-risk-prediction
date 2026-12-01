import json
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
from data_preparation import clean, load_raw, split  # noqa: E402


@pytest.fixture(scope="module")
def data():
    return clean(load_raw())


def test_clean_removes_duplicates_and_encodes(data):
    assert len(data) == 251
    assert not data.duplicated().any()
    assert list(data.columns) == config.FEATURES + [config.TARGET]
    binary = [c for c in data.columns if c != "age"]
    assert data[binary].isin([0, 1]).all().all()


def test_split_has_no_patient_overlap_and_is_stratified(data):
    train, test = split(data)
    assert len(pd.merge(train, test, how="inner")) == 0
    assert abs(train[config.TARGET].mean() - test[config.TARGET].mean()) < 0.05


needs_model = pytest.mark.skipif(not config.MODEL_PATH.exists(), reason="run model_training.py first")


@needs_model
def test_test_metrics_meet_minimums():
    t = json.loads(config.METADATA_PATH.read_text())["test"]
    assert t["roc_auc"] > 0.9 and t["sensitivity_recall"] > 0.85


@needs_model
def test_classic_symptoms_raise_risk():
    from prediction import predict_risk
    none = predict_risk(40, True, {})
    classic = predict_risk(40, True, {"polyuria": True, "polydipsia": True, "sudden_weight_loss": True})
    assert classic["probability"] > none["probability"]
    assert classic["at_risk"] and not none["at_risk"]


@needs_model
def test_predict_risk_validates_input():
    from prediction import predict_risk
    with pytest.raises(ValueError):
        predict_risk(40, True, {"headache": True})
    with pytest.raises(ValueError):
        predict_risk(0, True, {})
