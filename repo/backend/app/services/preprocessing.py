"""Adapt public API inputs to the release pipeline."""
from __future__ import annotations

import json
from collections.abc import Collection
from functools import lru_cache
from typing import TYPE_CHECKING

import numpy as np
import pandas as pd

from app.core.config import settings
from app.features import add_derived_features

if TYPE_CHECKING:  # type hints only: keeps this module free of FastAPI/pydantic at runtime
    from app.schemas.prediction import PredictionRequest

@lru_cache(maxsize=1)
def get_locations() -> tuple[str, ...]:
    """Read locations.json once. Restart the server if the file changes."""
    path = settings.LOCATIONS_PATH
    if not path.exists():
        raise FileNotFoundError(f"locations.json not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not (isinstance(data, list) and data and all(isinstance(x, str) for x in data)):
        raise ValueError("locations.json invalid: expected a non-empty list of strings")
    if "other" not in data:
        raise ValueError("locations.json invalid: must contain 'other'")
    return tuple(data)


def normalize_location(location: str, known: Collection[str]) -> str:
    """Return the known location or send it to the pipeline's unknown-category fallback."""
    cleaned = location.strip().lower()
    return cleaned if cleaned in known else "other"


def build_dataframe(request: "PredictionRequest", locations: Collection[str]) -> pd.DataFrame:
    data = {
        "area_sqft": [request.area_sqft],
        "area_type": [request.area_type],
        "bedroom_count": [float(request.bedroom_count) if request.bedroom_count is not None else np.nan],
        "floor_num": [request.floor_num],
        "total_floors": [float(request.total_floors) if request.total_floors is not None else np.nan],
        "bathroom": [request.bathroom],
        "balcony": [float(request.balcony) if request.balcony is not None else np.nan],
        "location": [normalize_location(request.location, locations)],
        "Furnishing": [request.furnishing],
        "Transaction": [request.transaction],
        "Ownership": [request.ownership],
        "facing": [request.facing],
    }
    return add_derived_features(pd.DataFrame(data))
