"""Vercel entry point: exposes the FastAPI `app`."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.main import app  # noqa: E402,F401  (Vercel looks for the `app` variable)
