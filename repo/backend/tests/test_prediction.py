"""HTTP tests for the model endpoints and public request validation."""


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_locations_shape(client):
    r = client.get("/locations")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body["locations"], list) and body["locations"]
    assert "other" in body["locations"]


def test_predict_happy_path(client, valid_payload):
    r = client.post("/predict", json=valid_payload)
    assert r.status_code == 200
    price = r.json()["predicted_price"]
    assert isinstance(price, float) and price > 0


def test_predict_missing_field_422(client, valid_payload):
    del valid_payload["facing"]
    assert client.post("/predict", json=valid_payload).status_code == 422


def test_predict_invalid_enum_422(client, valid_payload):
    valid_payload["furnishing"] = "Fancy"
    assert client.post("/predict", json=valid_payload).status_code == 422


def test_predict_unknown_field_422(client, valid_payload):
    valid_payload["colour"] = "blue"          # extra="forbid"
    assert client.post("/predict", json=valid_payload).status_code == 422


def test_predict_area_out_of_range_422(client, valid_payload):
    for bad in (10, 60_000):
        valid_payload["carpet_area_sqft"] = bad
        assert client.post("/predict", json=valid_payload).status_code == 422, bad


def test_predict_unknown_location_ok(client, valid_payload):
    valid_payload["location"] = "a-place-that-does-not-exist"
    assert client.post("/predict", json=valid_payload).status_code == 200


def test_predict_location_case_insensitive(client, valid_payload):
    base = client.post("/predict", json=valid_payload).json()["predicted_price"]
    valid_payload["location"] = "  " + valid_payload["location"].upper() + " "
    r = client.post("/predict", json=valid_payload)
    assert r.status_code == 200
    assert r.json()["predicted_price"] == base


def test_predict_with_new_inputs_and_unknown_balcony(client, valid_payload):
    valid_payload["area_sqft"] = valid_payload.pop("carpet_area_sqft")
    valid_payload.update(area_type="super", bedroom_count=3, total_floors=8, balcony=None)
    assert client.post("/predict", json=valid_payload).status_code == 200
    valid_payload["total_floors"] = 2
    assert client.post("/predict", json=valid_payload).status_code == 422
