"""Shared training constants and training/serving contract."""
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
MODELS_DIR = REPO_ROOT / "backend" / "models"
FRONTEND_ASSETS_DIR = REPO_ROOT / "frontend" / "src" / "assets"

RANDOM_STATE = 42
TEST_SIZE = 0.2
TOP_N_LOCATIONS = 50
AREA_RANGE = (50, 50_000)
PPSF_QUANTILES = (0.01, 0.99)
SQM_TO_SQFT = 10.764
SQYRD_TO_SQFT = 9.0

