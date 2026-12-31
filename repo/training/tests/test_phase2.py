import numpy as np
import pandas as pd

from training.experiment_features import build_experiment_preprocessor, feature_columns
from training.phase2 import prepare_splits


def make_raw():
    base = {
        "Title": "3 BHK Flat for Sale",
        "Description": "Corner unit with two entrances and a south facing shared garden. Asking 70 Lac.",
        "Amount(in rupees)": "70 Lac",
        "Price (in rupees)": 7000,
        "location": "New-Delhi",
        "Carpet Area": "1000 sqft",
        "Super Area": None,
        "Floor": "4 out of 4",
        "Bathroom": "2",
        "Balcony": "0",
        "Furnishing": "Furnished",
        "Transaction": "Resale",
        "Ownership": "Freehold",
        "facing": "South",
    }
    rows = [
        base,
        base,
        {
            **base,
            "Description": "CORNER unit with two entrances and a south facing shared garden. Asking ₹80 Lac!",
            "Amount(in rupees)": "80 Lac",
        },
        {
            **base, "Title": "Studio apartment", "Description": None, "Balcony": None,
            "Carpet Area": None, "Super Area": "500 sqft", "Floor": "Ground out of 4",
        },
        {**base, "Title": "1 BHK Flat for Sale", "Description": "Short", "Floor": "7 out of 3"},
        {**base, "Title": "1 BHK Flat for Sale", "Description": "Short", "Floor": "7 out of 3", "Balcony": "1"},
        {**base, "Transaction": "Rent/Lease"},
    ]
    rows.extend({**base, "Carpet Area": f"{2000 + i} sqft", "location": f"city-{i}"} for i in range(20))
    return pd.DataFrame(dict(row, Index=index) for index, row in enumerate(rows))


def test_duplicate_and_price_changed_listings_stay_in_one_partition_and_fold():
    raw = make_raw()
    train, test, summary = prepare_splits(raw)
    listings = pd.concat([train, test]).set_index("source_row")

    assert summary["rows_after_exact_deduplication"] == len(raw) - 1
    assert summary["rent_rows_excluded"] == 1
    assert summary["groups_with_multiple_rows"] == 1
    assert not {1, 6} & set(listings.index)
    assert listings.loc[0, "listing_group"] == listings.loc[2, "listing_group"]
    assert listings.loc[4, "listing_group"] != listings.loc[5, "listing_group"]
    assert set(train["listing_group"]).isdisjoint(test["listing_group"])
    assert train.groupby("listing_group")["cv_fold"].nunique().eq(1).all()
    assert set(train["cv_fold"]) == set(range(5))
    pd.testing.assert_frame_equal(train, prepare_splits(raw)[0])


def test_features_keep_unknown_distinct_from_zero_and_exclude_price_inputs():
    train, test, _ = prepare_splits(make_raw())
    listings = pd.concat([train, test]).set_index("source_row")
    assert listings.loc[0, ["bedroom_count", "total_floors", "is_top_floor", "balcony_missing"]].tolist() == [3, 4, 1, 0]
    studio = listings.loc[3]
    assert studio[["bedroom_count", "area_type", "area_sqft", "floor_num", "is_top_floor"]].tolist() == [0, "super", 500, 0, 0]
    assert pd.isna(studio["balcony"])
    assert studio["balcony_missing"] == 1
    assert listings.loc[4, ["total_floors", "is_top_floor"]].isna().all()

    inputs = list(feature_columns("building"))
    assert not {"price_clean", "Price (in rupees)", "Title", "Description", "listing_group", "source_row", "cv_fold"}.intersection(inputs)
    preprocessor = build_experiment_preprocessor("building")
    preprocessor.fit(train[inputs])
    transformed = preprocessor.transform(test[inputs])
    assert transformed.shape[0] == len(test)
    assert np.isfinite(transformed).all()
