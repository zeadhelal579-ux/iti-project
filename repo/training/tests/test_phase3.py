import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor

from backend.app.features import predict_prices
from training.phase3 import configure_target, rank_candidates


def test_log_target_predictions_are_converted_to_inr():
    x = np.array([[1], [2], [3]])
    estimator = configure_target(DummyRegressor(), "log1p").fit(x, [3, 15, 63])
    np.testing.assert_allclose(predict_prices(estimator, x), [15, 15, 15])


def test_ranking_uses_row_weighted_mae_and_pooled_r2():
    prices = pd.Series([10.0, 20.0, 30.0, 40.0, 50.0, 60.0])
    fold_rows = [1, 1, 1, 1, 2]
    records = [
        {
            "model": model, "features": "baseline", "target_scale": "raw", "fold": fold,
            "rows": rows, "mae_inr": error, "mse_inr": error ** 2,
        }
        for model, errors in [("a", [2, 2, 2, 2, 12]), ("b", [5] * 5)]
        for fold, (rows, error) in enumerate(zip(fold_rows, errors))
    ]
    results = rank_candidates(records, prices)
    assert [row["model"] for row in results] == ["b", "a"]
    assert results[0]["mae_inr"] == 5
    assert results[0]["rmse_inr"] == 5
    assert results[0]["r2"] == 1 - (6 * 25) / ((prices - prices.mean()) ** 2).sum()
