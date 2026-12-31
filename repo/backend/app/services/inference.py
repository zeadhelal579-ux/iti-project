"""Load the trained Pipeline once and answer 'what is the price?'."""
from __future__ import annotations

import json
import logging
from typing import TYPE_CHECKING

import joblib
import numpy as np
import pandas as pd
import sklearn

from app.core.config import settings
from app.features import predict_prices
from app.services.preprocessing import build_dataframe, get_locations
from app.services.model_artifact import restore_model

if TYPE_CHECKING:
    from app.schemas.prediction import PredictionRequest

logger = logging.getLogger(__name__)


class ModelService:
    def __init__(self) -> None:
        self._pipeline = None
        self._feature_columns: tuple[str, ...] = ()

    def is_loaded(self) -> bool:
        return self._pipeline is not None

    def load(self) -> None:
        if self._pipeline is not None:
            return
        path = settings.MODEL_PATH
        if not path.exists():
            metadata = json.loads(settings.METRICS_PATH.read_text(encoding="utf-8"))
            restore_model(path, metadata["candidate_sha256"])
        pipeline = joblib.load(path)  # pickle executes code: only load files you trained yourself
        if not hasattr(pipeline, "predict"):
            raise TypeError(f"{path} does not contain a model with .predict")

        # Single-row inference: thread-pool overhead is wasted. Measure before/after (not verified on Vercel).
        if "reg__n_jobs" in pipeline.get_params():
            pipeline.set_params(reg__n_jobs=1)

        metrics = json.loads(settings.METRICS_PATH.read_text(encoding="utf-8"))
        columns = tuple(pipeline.feature_names_in_)
        if list(columns) != metrics["feature_columns"]:
            raise ValueError("Model input columns differ from the release metadata")
        self._warn_on_version_mismatch(metrics["versions"])
        self._feature_columns = columns
        self._pipeline = pipeline
        logger.info("model loaded: %s", path)

    def _warn_on_version_mismatch(self, trained: dict) -> None:
        runtime = {"scikit_learn": sklearn.__version__, "pandas": pd.__version__, "numpy": np.__version__}
        for lib, now in runtime.items():
            if trained.get(lib) != now:
                logger.warning("version mismatch for %s: trained=%s runtime=%s", lib, trained.get(lib), now)

    def predict(self, df: pd.DataFrame) -> float:
        if self._pipeline is None:
            raise RuntimeError("Model not loaded")
        return float(predict_prices(self._pipeline, df.loc[:, list(self._feature_columns)])[0])


model_service = ModelService()


def predict_price(request: "PredictionRequest") -> float:
    df = build_dataframe(request, get_locations())
    return round(model_service.predict(df), 2)
