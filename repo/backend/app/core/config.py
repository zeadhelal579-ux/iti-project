"""Runtime settings for the API and its release artifacts."""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Computed from this file's location, NOT from the working directory (Vercel's cwd is the project root).
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    APP_NAME: str = "House Price Prediction API"
    APP_VERSION: str = "2.0.0"

    MODEL_PATH: Path = BACKEND_DIR / "models" / "house_price.pkl"
    LOCATIONS_PATH: Path = BACKEND_DIR / "models" / "locations.json"
    METRICS_PATH: Path = BACKEND_DIR / "models" / "model_metrics.json"

    # In .env this must be a JSON array: CORS_ORIGINS=["http://localhost:5173"]
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
