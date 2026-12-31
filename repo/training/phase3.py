"""Compare regressors on the frozen Phase 2 folds and refit the selected candidate."""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import PredefinedSplit
from sklearn.pipeline import Pipeline
from threadpoolctl import threadpool_limits

from backend.app.features import FEATURE_ADDITIONS, feature_columns, predict_prices
from training.config import DATA_DIR, RANDOM_STATE
from training.experiment_features import build_experiment_preprocessor
from training.phase2 import CV_FOLDS, TARGET, sha256

TARGET_SCALES = ("raw", "log1p")


def make_regressors() -> dict:
    return {
        "ridge": Ridge(alpha=1.0),
        "random_forest": RandomForestRegressor(
            n_estimators=120, max_depth=22, min_samples_leaf=3, max_features=0.7,
            n_jobs=1, random_state=RANDOM_STATE,
        ),
        "hist_gradient_boosting": HistGradientBoostingRegressor(
            max_iter=330, learning_rate=0.06, max_leaf_nodes=31, l2_regularization=1.0,
            early_stopping=False, random_state=RANDOM_STATE,
        ),
    }


def configure_target(regressor, scale: str):
    if scale == "log1p":
        return TransformedTargetRegressor(regressor=regressor, func=np.log1p, inverse_func=np.expm1)
    if scale == "raw":
        return regressor
    raise ValueError(f"Unknown target scale: {scale}")


def load_training_data(path: Path) -> tuple[pd.DataFrame, str]:
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    train_file = path / "train.csv.gz"
    digest = sha256(train_file)
    if digest != manifest["output_sha256"][train_file.name]:
        raise ValueError("Training file checksum differs from the Phase 2 manifest")
    expected_features = {stage: list(feature_columns(stage)) for stage in FEATURE_ADDITIONS}
    if manifest["feature_sets"] != expected_features or manifest["target"] != TARGET:
        raise ValueError("Phase 2 columns differ from the current feature configuration")

    frame = pd.read_csv(train_file)
    if len(frame) != manifest["rows_train"]:
        raise ValueError("Unexpected number of training rows")
    if set(frame["cv_fold"]) != set(range(CV_FOLDS)) or frame["listing_group"].isna().any():
        raise ValueError("Missing or invalid Phase 2 folds or listing groups")
    if frame.groupby("listing_group")["cv_fold"].nunique().gt(1).any():
        raise ValueError("A listing group crosses validation folds")
    if not np.isfinite(frame[TARGET]).all() or not frame[TARGET].gt(0).all():
        raise ValueError("Training prices must be positive finite amounts in INR")
    return frame, digest


def evaluate_fold(fold: int, fit: pd.DataFrame, validation: pd.DataFrame) -> list[dict]:
    records = []
    y_fit, y_val = fit[TARGET], validation[TARGET]
    with threadpool_limits(limits=1):
        for stage in FEATURE_ADDITIONS:
            columns = list(feature_columns(stage))
            prep = build_experiment_preprocessor(stage)
            x_fit = prep.fit_transform(fit[columns])
            x_val = prep.transform(validation[columns])
            for scale in TARGET_SCALES:
                for name, regressor in make_regressors().items():
                    estimator = configure_target(regressor, scale).fit(x_fit, y_fit)
                    prediction = predict_prices(estimator, x_val)
                    records.append({
                        "model": name,
                        "features": stage,
                        "target_scale": scale,
                        "fold": fold,
                        "rows": len(y_val),
                        "mae_inr": float(mean_absolute_error(y_val, prediction)),
                        "mse_inr": float(mean_squared_error(y_val, prediction)),
                        "r2": float(r2_score(y_val, prediction)),
                    })
            print(f"Fold {fold + 1}/{CV_FOLDS}: finished {stage}", flush=True)
    return records


def rank_candidates(records: list[dict], y: pd.Series) -> list[dict]:
    """Pool metrics over all out-of-fold predictions before selecting by INR MAE."""
    total_variance = float(np.square(y - y.mean()).sum())
    if total_variance <= 0.0:
        raise ValueError("Training prices have no variation")
    ranking = []
    keys = ["model", "features", "target_scale"]
    for (model, stage, scale), group in pd.DataFrame(records).groupby(keys):
        if len(group) != CV_FOLDS or set(group["fold"]) != set(range(CV_FOLDS)) or group["rows"].sum() != len(y):
            raise ValueError(f"Incomplete CV results for {model}/{stage}/{scale}")
        sse = float((group["mse_inr"] * group["rows"]).sum())
        ranking.append({
            "model": model,
            "features": stage,
            "target_scale": scale,
            "mae_inr": float(np.average(group["mae_inr"], weights=group["rows"])),
            "rmse_inr": math.sqrt(sse / len(y)),
            "r2": 1.0 - sse / total_variance,
            "fold_mae_std_inr": float(group["mae_inr"].std(ddof=0)),
        })
    return sorted(ranking, key=lambda row: (row["mae_inr"], row["rmse_inr"]))


def train_candidates(data_dir: Path, output_dir: Path, workers: int) -> dict:
    train, digest = load_training_data(data_dir)
    cv = PredefinedSplit(train["cv_fold"])
    print(f"Training on {len(train):,} rows in {CV_FOLDS} frozen folds with {workers} worker(s).", flush=True)
    with joblib.parallel_config(backend="loky", inner_max_num_threads=1):
        by_fold = joblib.Parallel(n_jobs=workers)(
            joblib.delayed(evaluate_fold)(fold, train.iloc[fit], train.iloc[val])
            for fold, (fit, val) in enumerate(cv.split())
        )
    records = [record for fold_records in by_fold for record in fold_records]
    ranking = rank_candidates(records, train[TARGET])
    selected = ranking[0]
    print(f"Refitting {selected['model']} / {selected['features']} / {selected['target_scale']}.", flush=True)
    columns = list(feature_columns(selected["features"]))
    estimator = make_regressors()[selected["model"]]
    pipeline = Pipeline([
        ("prep", build_experiment_preprocessor(selected["features"])),
        ("reg", configure_target(estimator, selected["target_scale"])),
    ])
    with threadpool_limits(limits=workers):
        pipeline.fit(train[columns], train[TARGET])

    output_dir.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=output_dir) as staging:
        model_path = Path(staging) / "candidate.joblib"
        joblib.dump(pipeline, model_path, compress=3)
        sample = train[columns].iloc[:10]
        reloaded = joblib.load(model_path)
        np.testing.assert_allclose(predict_prices(reloaded, sample), predict_prices(pipeline, sample), rtol=1e-12)

        report = {
            "trained_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "training_data_sha256": digest,
            "training_rows": len(train),
            "validation_folds": CV_FOLDS,
            "selection_metric": "pooled out-of-fold MAE in INR",
            "random_state": RANDOM_STATE,
            "versions": {
                "python": sys.version.split()[0], "scikit_learn": sklearn.__version__,
                "pandas": pd.__version__, "numpy": np.__version__, "joblib": joblib.__version__,
            },
            "model_parameters": {name: model.get_params() for name, model in make_regressors().items()},
            "selected": selected,
            "selected_feature_columns": columns,
            "candidate_sha256": sha256(model_path),
            "ranking": ranking,
            "fold_results": records,
        }
        report_path = Path(staging) / "cv_results.json"
        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        model_path.replace(output_dir / model_path.name)
        report_path.replace(output_dir / report_path.name)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR / "phase2")
    parser.add_argument("--output-dir", type=Path, default=DATA_DIR / "phase3")
    parser.add_argument("--workers", type=int, choices=range(1, CV_FOLDS + 1), default=4)
    args = parser.parse_args()
    outcome = train_candidates(args.data_dir, args.output_dir, args.workers)
    print(f"Saved candidate and CV results in {args.output_dir}\n{outcome['selected']}")


if __name__ == "__main__":
    main()
