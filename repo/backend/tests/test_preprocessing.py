"""Unit tests for backend preprocessing service (no model artifact required)."""
from app.schemas.prediction import PredictionRequest
from app.features import feature_columns
from app.services.preprocessing import build_dataframe, normalize_location


def test_normalize_location_known():
    known = ("mumbai", "other", "thane")
    assert normalize_location("  THANE ", known) == "thane"


def test_normalize_location_unknown_falls_back_to_other():
    known = ("mumbai", "other", "thane")
    assert normalize_location("unknown-city", known) == "other"


def test_build_dataframe_matches_training_features():
    req = PredictionRequest(
        location="Thane",
        area_sqft=1200.0,
        area_type="super",
        bedroom_count=3,
        floor_num=5,
        total_floors=5,
        bathroom=2,
        balcony=None,
        furnishing="Semi-Furnished",
        transaction="Resale",
        ownership="Freehold",
        facing="East",
    )
    df = build_dataframe(req, ("other", "thane"))
    assert set(df.columns) == set(feature_columns("building"))
    assert len(df) == 1
    assert df.loc[0, "location"] == "thane"
    assert df.loc[0, "area_sqft"] == 1200.0
    assert df.loc[0, "city_area_band"] == "thane:1000-1249"
    assert df.loc[0, "area_type"] == "super"
    assert df.loc[0, "is_top_floor"] == 1
    assert df.loc[0, "balcony_missing"] == 1
