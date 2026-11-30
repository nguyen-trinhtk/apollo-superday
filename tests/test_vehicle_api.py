"""Component tests: every endpoint over HTTP against an in-memory database.
Validation rules are covered in test_vehicle_schema.py; here we check how they surface over HTTP."""

import json

import pytest
from fastapi.testclient import TestClient

from app import main
from app.crud import vehicle as crud

VIN = "1HGCM82633A004352"
OTHER_VIN = "1FTFW1ET5DFC10312"  # sorts before VIN
URL = f"/vehicle/{VIN}"
VALID = {
    "vin": VIN,
    "manufacturer_name": "Honda",
    "description": "Sedan",
    "horse_power": 200,
    "model_name": "Accord",
    "model_year": 2003,
    "purchase_price": 25999.99,
    "fuel_type": "Gasoline",
}
UPDATED = {**VALID, "description": "Coupe", "horse_power": 240, "purchase_price": 21000.5}
JSON = {"Content-Type": "application/json"}


@pytest.fixture
def created(client):
    """VALID stored before the test"""
    r = client.post("/vehicle", json=VALID)
    assert r.status_code == 201
    return r.json()


def assert_error(r, status: int) -> dict:
    """Check status and the shared error shape; return the body"""
    assert r.status_code == status
    body = r.json()
    assert set(body) == {"status", "message", "errors"} and body["status"] == status
    return body


def error_fields(r) -> list[str]:
    """Fields listed in a 422 response"""
    return [e["field"] for e in assert_error(r, 422)["errors"]]


# --- GET /vehicle: every record, ordered by id ---
def test_list_empty(client):
    r = client.get("/vehicle")
    assert r.status_code == 200 and r.json() == []


def test_list_all_in_id_order(client, created):
    second = client.post("/vehicle", json={**VALID, "vin": OTHER_VIN}).json()
    assert client.get("/vehicle").json() == [created, second]


# --- POST /vehicle: 201 with the stored vehicle and its id ---
def test_create(client):
    r = client.post("/vehicle", json=VALID)
    assert r.status_code == 201
    body = r.json()
    assert isinstance(body.pop("id"), int) and body == VALID
    assert client.get(URL).json() == r.json()  # persisted


def test_create_stores_vin_uppercase(client):
    r = client.post("/vehicle", json={**VALID, "vin": f" {VIN.lower()} "})
    assert r.json()["vin"] == VIN and client.get(URL).status_code == 200


@pytest.mark.parametrize("price", [0, 0.1, 25999.99, 9999999999.99])
def test_create_price_round_trips_as_number(client, price):
    client.post("/vehicle", json={**VALID, "purchase_price": price})
    assert client.get(URL).json()["purchase_price"] == price


# --- POST /vehicle: 409 for a VIN that exists in any case ---
@pytest.mark.parametrize("vin", [VIN, VIN.lower()])
def test_create_duplicate_vin_409(client, created, vin):
    r = client.post("/vehicle", json={**VALID, "vin": vin, "model_name": "Civic"})
    assert assert_error(r, 409)["message"] == f"Vehicle {VIN} already exists"
    assert client.get("/vehicle").json() == [created]  # unchanged, session still usable


# --- POST /vehicle: 422 for invalid attributes, nothing stored ---
@pytest.mark.parametrize(
    "overrides, field",
    [
        ({"vin": "bad"}, "vin"),
        ({"horse_power": "200"}, "horse_power"),  # strict types
        ({"fuel_type": None}, "fuel_type"),  # null
        ({"model_year": 1885}, "model_year"),  # out of range
        ({"color": "red"}, "color"),  # unknown field
        ({"id": 1}, "id"),  # id is assigned by the system
    ],
)
def test_create_invalid_field_422(client, overrides, field):
    assert error_fields(client.post("/vehicle", json={**VALID, **overrides})) == [field]
    assert client.get("/vehicle").json() == []


def test_create_422_lists_every_error(client):
    assert sorted(error_fields(client.post("/vehicle", json={}))) == sorted(VALID)


def test_422_body(client):
    body = assert_error(client.post("/vehicle", json={**VALID, "vin": "bad"}), 422)
    assert body["message"] == "Validation failed"
    msg = "VIN must be 17 characters: digits and letters except I, O, Q"  # no "Value error, "
    assert body["errors"] == [{"field": "vin", "message": msg}]


# --- POST /vehicle: 400 when the body isn't a JSON object ---
@pytest.mark.parametrize("content", ['{"vin": ', "{'vin': 1}"])
def test_create_malformed_json_400(client, content):
    body = assert_error(client.post("/vehicle", content=content, headers=JSON), 400)
    assert body["message"].startswith("Malformed JSON: ") and body["errors"] == []


@pytest.mark.parametrize("content", ["[]", json.dumps([VALID]), '"vehicle"', "1", "null", ""])
def test_create_non_object_400(client, content):
    r = client.post("/vehicle", content=content, headers=JSON)
    assert assert_error(r, 400)["message"] == "Request body must be a JSON object"


def test_create_non_json_content_type_400(client):
    r = client.post("/vehicle", content=json.dumps(VALID), headers={"Content-Type": "text/plain"})
    assert_error(r, 400)


# --- GET /vehicle/{vin}: case-insensitive lookup, 404 when absent ---
@pytest.mark.parametrize("vin", [VIN, VIN.lower()])
def test_get(client, created, vin):
    r = client.get(f"/vehicle/{vin}")
    assert r.status_code == 200 and r.json() == created


@pytest.mark.parametrize("vin", [OTHER_VIN, "abc"])  # unknown, not a valid VIN
def test_get_unknown_404(client, created, vin):
    r = client.get(f"/vehicle/{vin}")
    assert assert_error(r, 404)["message"] == f"Vehicle {vin.upper()} not found"


# --- PUT /vehicle/{vin}: full replacement of an existing vehicle, VIN can't change ---
@pytest.mark.parametrize("path_vin, body_vin", [(VIN, VIN), (VIN.lower(), VIN), (VIN, VIN.lower())])
def test_update(client, created, path_vin, body_vin):
    r = client.put(f"/vehicle/{path_vin}", json={**UPDATED, "vin": body_vin})
    assert r.status_code == 200 and r.json() == {**UPDATED, "id": created["id"]}
    assert client.get(URL).json() == r.json()  # persisted


@pytest.mark.parametrize("path_vin", [VIN, OTHER_VIN])  # OTHER_VIN: 404 wins over VIN mismatch
def test_update_unknown_404(client, path_vin):
    r = client.put(f"/vehicle/{path_vin}", json=VALID)
    assert assert_error(r, 404)["message"] == f"Vehicle {path_vin} not found"


def test_update_vin_mismatch_422(client, created):
    body = assert_error(client.put(URL, json={**UPDATED, "vin": OTHER_VIN}), 422)
    msg = f"Body VIN {OTHER_VIN} does not match path VIN {VIN}"
    assert body["errors"] == [{"field": "vin", "message": msg}]
    assert client.get(URL).json() == created


@pytest.mark.parametrize(
    "body, field",
    [
        ({k: v for k, v in UPDATED.items() if k != "fuel_type"}, "fuel_type"),  # partial body
        ({**UPDATED, "horse_power": 0}, "horse_power"),
    ],
)
def test_update_invalid_422(client, created, body, field):
    assert error_fields(client.put(URL, json=body)) == [field]
    assert client.get(URL).json() == created


def test_update_malformed_json_400(client, created):
    assert_error(client.put(URL, content="{", headers=JSON), 400)


# --- DELETE /vehicle/{vin}: 204 with no body, record gone ---
@pytest.mark.parametrize("vin", [VIN, VIN.lower()])
def test_delete(client, created, vin):
    r = client.delete(f"/vehicle/{vin}")
    assert r.status_code == 204 and r.content == b""
    assert client.get("/vehicle").json() == []
    assert client.post("/vehicle", json=VALID).status_code == 201  # VIN free again


def test_delete_unknown_404(client):
    assert assert_error(client.delete(URL), 404)["message"] == f"Vehicle {VIN} not found"


# --- Framework and unexpected errors: same JSON shape ---
def test_unknown_route_404(client):
    assert_error(client.get("/vehicles"), 404)


@pytest.mark.parametrize("url, allow", [("/vehicle", "GET, POST"), (URL, "DELETE, GET, PUT")])
def test_method_not_allowed_405(client, url, allow):
    r = client.patch(url, json=VALID)
    assert_error(r, 405)
    assert r.headers["allow"] == allow  # every method on the path, not just the first route's


def test_unhandled_error_500(client, monkeypatch):
    def boom(_db):
        raise RuntimeError("secret internals")

    monkeypatch.setattr(crud, "list_vehicles", boom)
    r = TestClient(main.app, raise_server_exceptions=False).get("/vehicle")
    assert assert_error(r, 500)["message"] == "Internal server error"
    assert "secret" not in r.text
