"""Feature names and deterministic transformations shared by training and serving."""
import numpy as np
import pandas as pd

BASE_NUMERIC = ("area_sqft", "floor_num", "bathroom", "balcony")
BASE_CATEGORICAL = ("Furnishing", "Transaction", "Ownership", "facing")
FEATURE_ADDITIONS = {
    "baseline": (),
    "bedrooms": ("bedroom_count",),
    "area_type": ("area_type",),
    "missingness": ("balcony_missing",),
    "city_area": ("city_area_band",),
    "building": ("total_floors", "is_top_floor"),
}
AREA_BAND_EDGES = (0, 750, 1_000, 1_250, 1_500, 2_000, 3_000, np.inf)
AREA_BAND_LABELS = ("under-750", "750-999", "1000-1249", "1250-1499", "1500-1999", "2000-2999", "3000-plus")


def feature_columns(stage: str) -> tuple[str, ...]:
    """Return the ordered inputs for a cumulative feature stage."""
    if stage not in FEATURE_ADDITIONS:
        raise ValueError(f"Unknown feature stage: {stage!r}")
    columns = ("location", *BASE_NUMERIC, *BASE_CATEGORICAL)
    for name, additions in FEATURE_ADDITIONS.items():
        columns += additions
        if name == stage:
            return columns


def add_derived_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Derive the features used by the fitted pipeline from structured listing data."""
    frame = frame.copy()
    total = frame["total_floors"]
    valid_total = total.gt(0) & (frame["floor_num"].isna() | frame["floor_num"].le(total))
    frame["total_floors"] = total.where(valid_total)
    frame["is_top_floor"] = frame["floor_num"].eq(total).astype(float).where(
        valid_total & frame["floor_num"].notna(),
    )
    frame["balcony_missing"] = frame["balcony"].isna().astype(int)
    area_band = pd.cut(frame["area_sqft"], AREA_BAND_EDGES, labels=AREA_BAND_LABELS, right=False)
    frame["city_area_band"] = frame["location"] + ":" + area_band.astype(str)
    return frame


def predict_prices(estimator, inputs) -> np.ndarray:
    """Return nonnegative predictions in INR for both raw and log-target pipelines."""
    predictions = estimator.predict(inputs)
    if not np.isfinite(predictions).all():
        raise ValueError("The model returned a non-finite price")
    return np.maximum(predictions, 0)
