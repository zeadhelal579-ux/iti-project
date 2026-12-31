# ITI House Price Prediction — Machine Learning

Original cleaning, feature engineering, grouped train/validation partitions, model comparisons, frozen holdout evaluation and reporting.

- `repo/training/phase2.py` prepares listings and partitions.
- `repo/training/phase3.py` trains and compares candidate models.
- `repo/training/phase4.py` evaluates the frozen holdout and can install the selected pipeline.
- `repo/backend/app/features.py` defines shared deterministic feature engineering.
- `repo/backend/models/parts/` preserves the exact original fitted Random Forest artifact.
- `repo/output/pdf/` contains the original PDF report, charts and metrics.
- `repo/training/results/` contains partition manifest and cross-validation results.

The raw Kaggle listing dataset remains local. Reproduce the pipeline by placing the documented dataset in `repo/data/` and following `repo/training/README.md`. Restore the existing trained model with the instructions in `repo/backend/models/README.md`.
