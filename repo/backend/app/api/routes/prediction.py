"""HTTP layer only: URLs -> services, exceptions -> status codes. No business logic here."""
import logging

from fastapi import APIRouter, HTTPException

from app.schemas.prediction import (
    HealthResponse, LocationsResponse, PredictionRequest, PredictionResponse,
)
from app.services.inference import predict_price
from app.services.preprocessing import get_locations

logger = logging.getLogger(__name__)
router = APIRouter()

# Plain `def` (not `async def`) on purpose: prediction is CPU-bound, and FastAPI runs `def`
# endpoints in a thread pool, so one slow request does not block the event loop.


@router.get("/health", response_model=HealthResponse)  # API-01
def health() -> HealthResponse:
    return HealthResponse()


@router.get("/locations", response_model=LocationsResponse)  # API-02
def list_locations() -> LocationsResponse:
    return LocationsResponse(locations=list(get_locations()))


@router.post("/predict", response_model=PredictionResponse)  # API-03
def predict(request: PredictionRequest) -> PredictionResponse:
    try:
        price = predict_price(request)
    except Exception:
        logger.exception("prediction failed")
        raise HTTPException(status_code=500, detail="Prediction failed")
    return PredictionResponse(predicted_price=price)
