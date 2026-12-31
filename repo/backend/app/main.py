"""Assemble the app and manage its lifecycle. No endpoints or business logic here."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import prediction
from app.core.config import settings
from app.services.inference import model_service
from app.services.preprocessing import get_locations
from app.utils.logging_config import setup_logging

setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Fail fast (L-10): a missing/corrupt artifact stops the server instead of serving wrong answers.
    model_service.load()
    locations = get_locations()
    logger.info("startup OK: %d locations", len(locations))
    yield
    logger.info("shutdown")


app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,          # no cookies in this project
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
app.include_router(prediction.router)
