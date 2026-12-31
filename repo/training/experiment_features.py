"""Feature sets for comparing successive additions on the same Phase 2 split."""
from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from training.config import TOP_N_LOCATIONS
from backend.app.features import BASE_CATEGORICAL, BASE_NUMERIC, add_derived_features, feature_columns


def derive_features(clean: pd.DataFrame, raw: pd.DataFrame) -> pd.DataFrame:
    """Extract only inputs available from property details, keeping missing values explicit."""
    frame = clean.rename(columns={"carpet_area_sqft": "area_sqft", "area_source": "area_type"}).copy()
    frame["location"] = frame["location"].astype("string").str.strip().str.lower().fillna("unknown")
    frame["location"] = frame["location"].replace("", "unknown")

    title = raw.loc[frame.index, "Title"].astype("string")
    bedrooms = pd.to_numeric(title.str.extract(r"(?i)\b(\d{1,2})\s*bhk\b", expand=False)).astype(float)
    studio = title.str.contains(r"(?i)\bstudio\b", na=False)
    frame["bedroom_count"] = bedrooms.mask(bedrooms.isna() & studio, 0)

    floor = raw.loc[frame.index, "Floor"].astype("string")
    frame["total_floors"] = pd.to_numeric(
        floor.str.extract(r"(?i)\bout\s+of\s+(\d+)\s*$", expand=False)
    ).astype(float)
    return add_derived_features(frame)


def build_experiment_preprocessor(stage: str) -> ColumnTransformer:
    """Return an unfitted transformer to fit inside each training fold."""
    columns = feature_columns(stage)
    numeric = [column for column in columns if column in (
        *BASE_NUMERIC, "bedroom_count", "balcony_missing", "total_floors", "is_top_floor",
    )]
    categorical = [column for column in columns if column in (*BASE_CATEGORICAL, "area_type")]
    if "balcony_missing" in columns:
        impute_categories = SimpleImputer(strategy="constant", fill_value="unknown", keep_empty_features=True)
    else:
        impute_categories = SimpleImputer(strategy="most_frequent", keep_empty_features=True)
    transformers = [
        ("numeric", Pipeline([
            ("impute", SimpleImputer(strategy="median", keep_empty_features=True)),
            ("scale", StandardScaler()),
        ]), numeric),
        ("categorical", Pipeline([
            ("impute", impute_categories),
            ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]), categorical),
        ("city", OneHotEncoder(
            handle_unknown="infrequent_if_exist", max_categories=TOP_N_LOCATIONS + 1, sparse_output=False,
        ), ["location"]),
    ]
    if "city_area_band" in columns:
        transformers.append(("city_area", OneHotEncoder(
            handle_unknown="infrequent_if_exist", min_frequency=20, sparse_output=False,
        ), ["city_area_band"]))
    return ColumnTransformer(transformers)
