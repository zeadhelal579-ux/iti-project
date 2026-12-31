import copy

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.preprocessing import get_locations

_VALID = {
    "carpet_area_sqft": 1200.0, "floor_num": 5, "bathroom": 2, "balcony": 1,
    "furnishing": "Semi-Furnished", "transaction": "Resale", "ownership": "Freehold", "facing": "East",
}


@pytest.fixture(scope="module")
def client():
    # `with` is required: it runs the lifespan, which loads the model.
    with TestClient(app) as c:
        yield c


@pytest.fixture
def valid_payload():
    payload = copy.deepcopy(_VALID)
    payload["location"] = get_locations()[0]  # a real location from the artifacts, not a hard-coded one
    return payload
