"""Unit tests for vehicle schemas. Uses model_validate on dicts, which is how FastAPI validates."""

import json
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.models.vehicle import Vehicle
from app.schemas.vehicle import MAX_HORSE_POWER, VehicleCreate, VehicleRead, VehicleUpdate

# Base valid payload, test will override this
VALID = {
    "vin": "1HGCM82633A004352",
    "manufacturer_name": "Honda",
    "description": "Sedan",
    "horse_power": 200,
    "model_name": "Accord",
    "model_year": 2003,
    "purchase_price": 25999.99,
    "fuel_type": "Gasoline",
}
TEXT_FIELDS = ["manufacturer_name", "description", "model_name", "fuel_type"]
INT_FIELDS = ["horse_power", "model_year"]


def errors_for(schema, data) -> dict[str, str]:
    """Map each failing field to its error type"""
    with pytest.raises(ValidationError) as exc:
        schema.model_validate(data)
    return {".".join(map(str, e["loc"])): e["type"] for e in exc.value.errors()}


def validate(**overrides):
    """Validate a payload formed by overriding `VALID`"""
    return VehicleCreate.model_validate({**VALID, **overrides})


# --- Valid body: create and update both accept a complete, well-formed vehicle ---
@pytest.mark.parametrize("schema", [VehicleCreate, VehicleUpdate])
def test_valid_payload(schema):
    v = schema.model_validate(VALID)
    assert v.model_dump() == {**VALID, "purchase_price": Decimal("25999.99")}


# --- Body shape: must be an object; all errors are reported at once ---
def test_all_errors_reported_at_once():
    assert set(errors_for(VehicleCreate, {})) == set(VALID)


def test_multiple_invalid_fields_all_reported():
    errors = errors_for(VehicleCreate, {**VALID, "vin": "bad", "horse_power": -1, "fuel_type": ""})
    assert set(errors) == {"vin", "horse_power", "fuel_type"}


@pytest.mark.parametrize("body", [[], [VALID], "vehicle", 1, None])
def test_non_object_body_rejected(body):
    assert errors_for(VehicleCreate, body) == {"": "model_type"}


# --- Unknown fields: forbidden, including id and wrong-case keys ---
def test_extra_field_rejected():
    assert errors_for(VehicleCreate, {**VALID, "color": "red"})["color"] == "extra_forbidden"


def test_id_in_request_rejected():
    assert errors_for(VehicleCreate, {**VALID, "id": 1})["id"] == "extra_forbidden"


def test_keys_case_sensitive():
    data = {k: v for k, v in VALID.items() if k != "vin"} | {"VIN": VALID["vin"]}
    assert errors_for(VehicleCreate, data) == {"vin": "missing", "VIN": "extra_forbidden"}


# --- Missing / null: every field is required and not nullable, on create and update ---
@pytest.mark.parametrize("schema", [VehicleCreate, VehicleUpdate])
@pytest.mark.parametrize("field", list(VALID))
def test_missing_field_rejected(schema, field):
    data = {k: v for k, v in VALID.items() if k != field}
    assert errors_for(schema, data)[field] == "missing"


@pytest.mark.parametrize("field", list(VALID))
def test_null_field_rejected(field):
    assert field in errors_for(VehicleCreate, {**VALID, field: None})


# --- Strict types: no coercion between JSON types ---
@pytest.mark.parametrize("field", INT_FIELDS)
@pytest.mark.parametrize("value", ["300", 300.0, 300.5, True, [], {}])
def test_int_fields_strict(field, value):
    assert field in errors_for(VehicleCreate, {**VALID, field: value})


@pytest.mark.parametrize("field", ["vin", *TEXT_FIELDS])
@pytest.mark.parametrize("value", [123, 1.5, True, [], {}])
def test_text_fields_strict(field, value):
    assert field in errors_for(VehicleCreate, {**VALID, field: value})


# --- VIN: ISO 3779 (17 chars, digits + letters except I/O/Q), case-insensitive, uppercased ---
@pytest.mark.parametrize(
    "vin", [" 1hgcm82633a004352 ", "1HgCm82633A004352", "\t1HGCM82633A004352\n"]
)
def test_vin_normalized(vin):
    assert validate(vin=vin).vin == VALID["vin"]


@pytest.mark.parametrize("vin", ["11111111111111111", "ABCDEFGHJKLMNPRST"])
def test_vin_all_digits_or_all_letters_ok(vin):
    assert validate(vin=vin).vin == vin


@pytest.mark.parametrize(
    "vin",
    [
        "1HGCM82633A00435",  # 16 chars
        "1HGCM82633A0043521",  # 18 chars
        "1HGCM82633A00435I",  # I not allowed
        "1HGCM82633A00435O",  # O not allowed
        "1HGCM82633A00435Q",  # Q not allowed
        "1hgcm82633a00435q",  # lowercase q not allowed either
        "1HGCM82633A00435-",  # symbol
        "1HGCM 82633A00435",  # inner space
        "1HGCM82633A0043É",  # non-ASCII letter
        "1HGCM82633A0043ß",  # 16 chars that become 17 after upper() ("ß" -> "SS")
        "1HGCM82633A0043２",  # full-width digit
        "",
        "   ",
    ],
)
def test_invalid_vin(vin):
    assert "vin" in errors_for(VehicleCreate, {**VALID, "vin": vin})


# --- Text fields: trimmed, must not be blank, any Unicode content allowed ---
def test_text_trimmed_inner_spaces_kept():
    assert validate(model_name="  Model 3 ").model_name == "Model 3"


def test_text_unicode_ok():
    assert validate(manufacturer_name="Citroën").manufacturer_name == "Citroën"


@pytest.mark.parametrize("field", TEXT_FIELDS)
@pytest.mark.parametrize("value", ["", "   ", "\t\n"])
def test_blank_text_rejected(field, value):
    assert field in errors_for(VehicleCreate, {**VALID, field: value})


# --- horse_power: 1 to MAX_HORSE_POWER (cap also keeps it inside SQLite's 64-bit INTEGER) ---
@pytest.mark.parametrize("hp", [1, MAX_HORSE_POWER])
def test_horse_power_bounds_ok(hp):
    assert validate(horse_power=hp).horse_power == hp


@pytest.mark.parametrize("hp", [0, -1, MAX_HORSE_POWER + 1, 2**63])
def test_horse_power_out_of_range(hp):
    assert "horse_power" in errors_for(VehicleCreate, {**VALID, "horse_power": hp})


# --- model_year: 1886 (first car) to next year (early releases) ---
@pytest.mark.parametrize("year", [1886, date.today().year, date.today().year + 1])
def test_model_year_bounds_ok(year):
    assert validate(model_year=year).model_year == year


@pytest.mark.parametrize("year", [1885, date.today().year + 2, 0, -2003])
def test_model_year_out_of_range(year):
    assert "model_year" in errors_for(VehicleCreate, {**VALID, "model_year": year})


# --- purchase_price: JSON number, >= 0, max 12 digits with 2 decimals (Numeric(12, 2)) ---
@pytest.mark.parametrize(
    "price, expected",
    [
        (0, "0"),
        (1, "1"),
        (0.1, "0.1"),  # float converted exactly, not 0.1000000000000000055...
        (19999.5, "19999.5"),
        (1e2, "100.0"),  # exponent notation
        (9999999999.99, "9999999999.99"),  # largest allowed
        (Decimal("25999.99"), "25999.99"),  # Python callers may pass Decimal
    ],
)
def test_price_ok(price, expected):
    assert validate(purchase_price=price).purchase_price == Decimal(expected)


@pytest.mark.parametrize(
    "price",
    [
        -0.01,
        1.234,  # 3 decimals
        1e-7,  # 7 decimals
        10000000000,  # 11 integer digits
        10**30,
        "25999.99",  # string, not number
        True,
        [],
        {},
        json.loads("NaN"),  # Python's json accepts NaN/Infinity, FastAPI uses it
        json.loads("Infinity"),
        json.loads("-Infinity"),
    ],
)
def test_price_invalid(price):
    assert "purchase_price" in errors_for(VehicleCreate, {**VALID, "purchase_price": price})


# --- Raw JSON input: same rules when parsing a JSON string ---
def test_json_mode_same_rules():
    v = VehicleCreate.model_validate_json(json.dumps({**VALID, "vin": VALID["vin"].lower()}))
    assert v.vin == VALID["vin"] and v.purchase_price == Decimal("25999.99")
    with pytest.raises(ValidationError):
        VehicleCreate.model_validate_json(json.dumps({**VALID, "horse_power": "200"}))


# --- Read schema: built from an ORM row, exposes id, price serialized as a JSON number ---
def test_read_from_orm_row():
    row = Vehicle(id=7, **VehicleCreate.model_validate(VALID).model_dump())
    read = VehicleRead.model_validate(row)
    assert read.id == 7
    assert read.vin == VALID["vin"]


def test_read_json_has_exact_keys():
    row = Vehicle(id=1, **{**VALID, "purchase_price": Decimal("25999.99")})
    assert set(VehicleRead.model_validate(row).model_dump(mode="json")) == {"id", *VALID}


@pytest.mark.parametrize(
    "stored, expected", [(Decimal("25999.99"), 25999.99), (Decimal("20000.00"), 20000.0)]
)
def test_read_serializes_price_as_number(stored, expected):
    row = Vehicle(id=1, **{**VALID, "purchase_price": stored})
    price = VehicleRead.model_validate(row).model_dump(mode="json")["purchase_price"]
    assert price == expected and isinstance(price, float)
