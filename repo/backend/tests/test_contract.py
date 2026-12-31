"""Release checks shared by local and CI test runs."""
import hashlib
import json
import math
from typing import get_args

import joblib
import numpy as np
import pandas as pd
import pytest
import sklearn

from app.core.config import BACKEND_DIR, settings
from app.schemas.prediction import PredictionRequest
from app.services.inference import model_service, predict_price
from app.features import feature_columns

FRONTEND_LOCATIONS = BACKEND_DIR.parent / "frontend" / "src" / "assets" / "locations.json"
ENUM_FIELDS = {"furnishing": "Furnishing", "transaction": "Transaction", "ownership": "Ownership", "facing": "facing"}


@pytest.fixture(scope="module")
def pipeline():
    return joblib.load(settings.MODEL_PATH)


@pytest.fixture(scope="module")
def metrics():
    return json.loads(settings.METRICS_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def encoder_categories(pipeline):
    prep = pipeline.named_steps["prep"]
    enc = prep.named_transformers_["categorical"].named_steps["encode"]
    columns = next(columns for name, _, columns in prep.transformers_ if name == "categorical")
    return dict(zip(columns, enc.categories_))


def test_feature_columns_match_pipeline(pipeline, metrics):
    assert list(pipeline.feature_names_in_) == list(feature_columns(metrics["selected"]["features"])) == metrics["feature_columns"]


def test_allowed_values_exist_in_encoder(encoder_categories):
    for field, column in ENUM_FIELDS.items():
        allowed = set(get_args(PredictionRequest.model_fields[field].annotation))
        seen = set(map(str, encoder_categories[column]))
        assert allowed <= seen, f"{field}: not in training data: {sorted(allowed - seen)}"


def test_locations_match_encoder(pipeline):
    locations = json.loads(settings.LOCATIONS_PATH.read_text(encoding="utf-8"))
    city = pipeline.named_steps["prep"].named_transformers_["city"].categories_[0]
    assert locations == sorted(set(city) - {"other"}) + ["other"]


def test_versions_match(metrics):
    runtime = {"scikit_learn": sklearn.__version__, "pandas": pd.__version__, "numpy": np.__version__}
    for lib, now in runtime.items():
        assert metrics["versions"][lib] == now, f"{lib}: trained={metrics['versions'][lib]} runtime={now}"


def test_release_artifact_matches_evaluated_candidate(metrics):
    with settings.MODEL_PATH.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == metrics["candidate_sha256"]
    assert sum(band["rows"] for band in metrics["price_bands"]) == metrics["rows"]["rows_test"]
    assert math.isfinite(metrics["holdout"]["mae_inr"])


def test_golden_sample():
    model_service.load()
    metrics = json.loads(settings.METRICS_PATH.read_text(encoding="utf-8"))
    golden = metrics["golden"]
    price = predict_price(PredictionRequest(**golden["input"]))
    assert price == golden["prediction"]


def test_frontend_locations_copy_in_sync():
    assert FRONTEND_LOCATIONS.exists(), f"missing {FRONTEND_LOCATIONS}"
    backend = json.loads(settings.LOCATIONS_PATH.read_text(encoding="utf-8"))
    assert json.loads(FRONTEND_LOCATIONS.read_text(encoding="utf-8")) == backend
