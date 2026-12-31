"""Evaluate the frozen candidate on held-out listings and generate the release report."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
import pandas as pd
from sklearn.metrics import mean_absolute_error, median_absolute_error, r2_score, root_mean_squared_error

from backend.app.features import add_derived_features, predict_prices
from training.config import DATA_DIR, FRONTEND_ASSETS_DIR, MODELS_DIR, REPO_ROOT
from training.phase2 import TARGET, sha256
from training.phase3 import load_training_data
from training.report import write_report

GOLDEN_INPUT = {
    "location": "new-delhi", "area_sqft": 1200.0, "area_type": "carpet", "bedroom_count": 3,
    "floor_num": 5, "total_floors": 10, "bathroom": 2, "balcony": 1,
    "furnishing": "Semi-Furnished", "transaction": "Resale", "ownership": "Freehold", "facing": "East",
}


def evaluate(data_dir: Path, candidate_dir: Path, output: Path, install_model: bool) -> dict:
    split_dir = data_dir / "phase2"
    train, train_sha256 = load_training_data(split_dir)
    split = json.loads((split_dir / "manifest.json").read_text(encoding="utf-8"))
    cv = json.loads((candidate_dir / "cv_results.json").read_text(encoding="utf-8"))
    candidate = candidate_dir / "candidate.joblib"
    test_file = split_dir / "test.csv.gz"
    test_sha256 = sha256(test_file)
    if train_sha256 != cv["training_data_sha256"] or sha256(candidate) != cv["candidate_sha256"]:
        raise ValueError("Candidate and training artifacts do not match the CV report")
    if test_sha256 != split["output_sha256"][test_file.name]:
        raise ValueError("Test data differs from the original split")
    test = pd.read_csv(test_file)
    if len(test) != split["rows_test"] or not set(train["listing_group"]).isdisjoint(test["listing_group"]):
        raise ValueError("The holdout does not match the Phase 2 split")
    columns = cv["selected_feature_columns"]
    pipeline = joblib.load(candidate)
    if pipeline.feature_names_in_.tolist() != columns:
        raise ValueError("Fitted inputs differ from the CV report")
    actual = test[TARGET]
    predictions = predict_prices(pipeline, test[columns])
    absolute_error = (actual - predictions).abs()
    quintiles = pd.qcut(actual, 5)
    bands = [
        {
            "band": f"Q{number}", "upper_inr": float(group["price"].max()),
            "rows": len(group), "mae_inr": float(group["error"].mean()),
        }
        for number, (_, group) in enumerate(
            pd.DataFrame({"price": actual, "error": absolute_error}).groupby(quintiles, observed=True), 1,
        )
    ]
    rename = {"furnishing": "Furnishing", "transaction": "Transaction", "ownership": "Ownership"}
    golden = add_derived_features(pd.DataFrame([GOLDEN_INPUT]).rename(columns=rename))
    metrics = {
        "selected": cv["selected"],
        "feature_columns": columns,
        "versions": cv["versions"],
        "trained_at": cv["trained_at"],
        "candidate_sha256": cv["candidate_sha256"],
        "training_data_sha256": train_sha256,
        "test_data_sha256": test_sha256,
        "rows": {key: split[key] for key in ("rows_raw", "rows_after_exact_deduplication", "rows_train", "rows_test")},
        "holdout": {
            "mae_inr": float(mean_absolute_error(actual, predictions)),
            "rmse_inr": float(root_mean_squared_error(actual, predictions)),
            "r2": float(r2_score(actual, predictions)),
            "median_absolute_error_inr": float(median_absolute_error(actual, predictions)),
        },
        "price_bands": bands,
        "golden": {
            "input": GOLDEN_INPUT,
            "prediction": round(float(predict_prices(pipeline, golden[columns])[0]), 2),
        },
    }
    output.mkdir(exist_ok=True, parents=True)
    write_report(metrics, cv, actual.to_numpy(), predictions, output)
    payload = json.dumps(metrics, indent=2) + "\n"
    (output / "metrics.json").write_text(payload, encoding="utf-8")
    if install_model:
        cities = pipeline.named_steps["prep"].named_transformers_["city"].categories_[0]
        locations = json.dumps(sorted(map(str, set(cities) - {"other"})) + ["other"], indent=2) + "\n"
        with TemporaryDirectory(dir=MODELS_DIR) as staging:
            staging_dir = Path(staging)
            shutil.copyfile(candidate, staging_dir / "house_price.pkl")
            (staging_dir / "locations.json").write_text(locations, encoding="utf-8")
            (staging_dir / "model_metrics.json").write_text(payload, encoding="utf-8")
            for item in ("house_price.pkl", "locations.json", "model_metrics.json"):
                (staging_dir / item).replace(MODELS_DIR / item)
        (FRONTEND_ASSETS_DIR / "locations.json").write_text(locations, encoding="utf-8")
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--candidate-dir", type=Path)
    parser.add_argument("--output", type=Path, default=REPO_ROOT / "output" / "pdf")
    parser.add_argument("--install-model", action="store_true", help="Install the evaluated candidate for local serving")
    args = parser.parse_args()
    metrics = evaluate(args.data_dir, args.candidate_dir or args.data_dir / "phase3", args.output, args.install_model)
    print(json.dumps(metrics["holdout"], indent=2))


if __name__ == "__main__":
    main()
