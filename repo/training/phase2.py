"""Prepare reproducible, group-separated data for the next training phase."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from sklearn.model_selection import GroupKFold, GroupShuffleSplit

from backend.app.features import FEATURE_ADDITIONS, feature_columns
from training.cleaning import clean_raw_dataframe
from training.config import DATA_DIR, PPSF_QUANTILES, RANDOM_STATE, TEST_SIZE
from training.experiment_features import derive_features

CV_FOLDS = 5
TARGET = "price_clean"
MONEY_IN_TEXT = re.compile(
    r"(?:₹|\brs\.?\s*|\binr\s*)\s*\d[\d,]*(?:\.\d+)?"
    r"(?:\s*(?:lakhs?|lacs?|crores?|cr)\b)?"
    r"|\b\d[\d,]*(?:\.\d+)?\s*(?:lakhs?|lacs?|crores?|cr)\b",
    re.IGNORECASE,
)


def normalize_text(values: pd.Series) -> pd.Series:
    text = values.astype("string").fillna("").str.casefold()
    return text.str.replace(r"[^\w]+", " ", regex=True).str.strip()


def listing_groups(raw: pd.DataFrame, features: pd.DataFrame) -> pd.Series:
    """Group close copies using non-price property details and price-masked description text."""
    source = raw.loc[features.index]
    description = source["Description"].astype("string").str.replace(MONEY_IN_TEXT, " ", regex=True)
    keys = pd.DataFrame({
        "city": normalize_text(source["location"]),
        "title": normalize_text(source["Title"]),
        "description": normalize_text(description),
        "area_type": features["area_type"],
        "area_sqft": features["area_sqft"].round(2),
        "floor": normalize_text(source["Floor"]),
    })
    # A short or missing description cannot distinguish listings with otherwise common details.
    enough_detail = (
        keys["city"].ne("") & keys["title"].ne("") & keys["description"].str.len().ge(30)
    )
    keys["row_if_incomplete"] = keys.index.where(~enough_detail, -1)
    ids, _ = pd.factorize(pd.MultiIndex.from_frame(keys), sort=False)
    return pd.Series(ids, index=features.index, name="listing_group")


def review_price_per_sqft(train: pd.DataFrame) -> dict:
    """Summarize unusual asking rates separately for each area measurement."""
    rate = train[TARGET] / train["area_sqft"]
    review = {}
    for area_type, values in rate.groupby(train["area_type"]):
        low, high = values.quantile(list(PPSF_QUANTILES))
        review[str(area_type)] = {
            "p01_inr_per_sqft": round(float(low), 2),
            "p99_inr_per_sqft": round(float(high), 2),
            "rows_below_p01": int(values.lt(low).sum()),
            "rows_above_p99": int(values.gt(high).sum()),
        }
    return review


def prepare_splits(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Derive features and assign a grouped holdout plus grouped validation folds."""
    unique = raw.reset_index(drop=True).drop_duplicates(
        subset=raw.columns.drop("Index", errors="ignore").tolist(),
    )
    clean, audit = clean_raw_dataframe(unique, preserve_index=True)
    rent = clean["Transaction"].eq("Rent/Lease")
    clean = clean.loc[~rent]
    features = derive_features(clean, unique)
    groups = listing_groups(unique, features)
    columns = [*feature_columns("building"), TARGET]
    listings = features[columns].assign(listing_group=groups, source_row=features.index)

    holdout = GroupShuffleSplit(n_splits=1, test_size=TEST_SIZE, random_state=RANDOM_STATE)
    train_rows, test_rows = next(holdout.split(listings, groups=groups))
    train = listings.iloc[train_rows].copy()
    test = listings.iloc[test_rows].copy()
    if train["listing_group"].nunique() < CV_FOLDS:
        raise ValueError(f"Need at least {CV_FOLDS} distinct training groups for cross-validation")

    folds = GroupKFold(n_splits=CV_FOLDS, shuffle=True, random_state=RANDOM_STATE)
    train["cv_fold"] = -1
    fold_column = train.columns.get_loc("cv_fold")
    for fold, (_, validation_rows) in enumerate(folds.split(train, groups=train["listing_group"])):
        train.iloc[validation_rows, fold_column] = fold

    group_sizes = pd.concat([train["listing_group"], test["listing_group"]]).value_counts()
    group_overlap = len(set(train["listing_group"]) & set(test["listing_group"]))
    if group_overlap or train["cv_fold"].lt(0).any() or train.groupby("listing_group")["cv_fold"].nunique().gt(1).any():
        raise RuntimeError("Listing groups or validation folds are inconsistent")

    summary = {
        "random_state": RANDOM_STATE,
        "test_group_fraction": TEST_SIZE,
        "rows_raw": len(raw),
        "rows_after_exact_deduplication": len(unique),
        "cleaning_rows": dict(audit),
        "rent_rows_excluded": int(rent.sum()),
        "rows_train": len(train),
        "rows_test": len(test),
        "groups_train": int(train["listing_group"].nunique()),
        "groups_test": int(test["listing_group"].nunique()),
        "groups_with_multiple_rows": int(group_sizes.gt(1).sum()),
        "groups_shared_across_train_and_test": group_overlap,
        "validation_folds": [
            {"fold": int(fold), "rows": len(part), "groups": int(part["listing_group"].nunique())}
            for fold, part in train.groupby("cv_fold")
        ],
        "training_missing_values": {str(name): int(count) for name, count in train.isna().sum().items() if count},
        "training_price_per_sqft_review": review_price_per_sqft(train),
        "target": TARGET,
        "feature_sets": {stage: list(feature_columns(stage)) for stage in FEATURE_ADDITIONS},
    }
    return train, test, summary


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DATA_DIR / "house_prices.csv")
    parser.add_argument("--output-dir", type=Path, default=DATA_DIR / "phase2")
    args = parser.parse_args()

    train, test, summary = prepare_splits(pd.read_csv(args.input))
    summary["input_sha256"] = sha256(args.input)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output_dir) as staging:
        temp_dir = Path(staging)
        tables = {"train.csv.gz": train, "test.csv.gz": test}
        for filename, frame in tables.items():
            frame.to_csv(temp_dir / filename, index=False, compression={"method": "gzip", "mtime": 0})
        summary["output_sha256"] = {filename: sha256(temp_dir / filename) for filename in tables}
        manifest = "manifest.json"
        (temp_dir / manifest).write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        for filename in (*tables, manifest):
            (temp_dir / filename).replace(args.output_dir / filename)
    print(f"Prepared {len(train):,} training and {len(test):,} test rows in {args.output_dir}")


if __name__ == "__main__":
    main()
