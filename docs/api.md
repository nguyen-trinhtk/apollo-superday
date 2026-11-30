# API Reference

Interactive docs (OpenAPI) are served at http://127.0.0.1:8000/docs while the app runs. The examples use the local URL. For the live service, replace `http://127.0.0.1:8000` with https://apollo-superday.onrender.com.

| Method | URI | Success | Description |
|---|---|---|---|
| `GET` | `/vehicle` | `200 OK` | List all vehicles, ordered by `id` |
| `POST` | `/vehicle` | `201 Created` | Create a vehicle |
| `GET` | `/vehicle/{vin}` | `200 OK` | Get a vehicle by VIN (any case) |
| `PUT` | `/vehicle/{vin}` | `200 OK` | Replace a vehicle's attributes |
| `DELETE` | `/vehicle/{vin}` | `204 No Content` | Delete a vehicle |

## Vehicle

`POST` and `PUT` take all 8 attributes. Responses also include the server-assigned `id`.

| Field | JSON type | Rules |
|---|---|---|
| `vin` | string | 17 characters, digits and letters except I, O, Q (ISO 3779). Case-insensitive, stored and returned uppercase |
| `manufacturer_name` | string | Trimmed, non-empty |
| `description` | string | Trimmed, non-empty |
| `horse_power` | integer | 1 to 10,000 |
| `model_name` | string | Trimmed, non-empty |
| `model_year` | integer | 1886 to next year |
| `purchase_price` | number | ≥ 0, at most 2 decimals, at most 9,999,999,999.99 |
| `fuel_type` | string | Trimmed, non-empty |

Types are strict: `"240"` is not an integer and `"25999.99"` is not a number. Unknown fields are rejected.

## Errors

Every error uses the same body. `errors` lists each invalid field on a `422` and is empty otherwise.

```json
{"status": 422, "message": "Validation failed", "errors": [{"field": "horse_power", "message": "Input should be a valid integer"}]}
```

| Status | When |
|---|---|
| `400` | The body can't be read as a vehicle: malformed JSON, not a JSON object, empty, or not sent as JSON |
| `404` | No vehicle has this VIN (including VINs that can't be valid, like `/vehicle/abc`), or an unknown route |
| `405` | Method not supported on the path. The `Allow` header lists the supported ones |
| `409` | `POST` with a VIN that already exists, in any case |
| `422` | The body is a JSON object but some attributes are invalid, or the `PUT` body VIN differs from the path VIN |
| `500` | Unexpected error. Details are logged, not returned |

## Examples

```bash
# Create → 201
curl -i -X POST http://127.0.0.1:8000/vehicle \
  -H 'Content-Type: application/json' \
  -d '{"vin": "1HGCM82633A004352", "manufacturer_name": "Honda", "description": "Sedan",
       "horse_power": 240, "model_name": "Accord", "model_year": 2023,
       "purchase_price": 25999.99, "fuel_type": "Gasoline"}'
```

```json
{"vin": "1HGCM82633A004352", "manufacturer_name": "Honda", "description": "Sedan", "horse_power": 240,
 "model_name": "Accord", "model_year": 2023, "purchase_price": 25999.99, "fuel_type": "Gasoline", "id": 1}
```

```bash
# List all → 200, array of vehicles
curl http://127.0.0.1:8000/vehicle

# Get one, VIN in any case → 200
curl http://127.0.0.1:8000/vehicle/1hgcm82633a004352

# Update: full body, VIN must match the path → 200, updated vehicle
curl -X PUT http://127.0.0.1:8000/vehicle/1HGCM82633A004352 \
  -H 'Content-Type: application/json' \
  -d '{"vin": "1HGCM82633A004352", "manufacturer_name": "Honda", "description": "Sedan, one owner",
       "horse_power": 240, "model_name": "Accord", "model_year": 2023,
       "purchase_price": 23500, "fuel_type": "Gasoline"}'

# Delete → 204, empty body
curl -i -X DELETE http://127.0.0.1:8000/vehicle/1HGCM82633A004352
```

Error cases:

```bash
# Same VIN again → 409
# {"status": 409, "message": "Vehicle 1HGCM82633A004352 already exists", "errors": []}

# Malformed JSON → 400
curl -X POST http://127.0.0.1:8000/vehicle -H 'Content-Type: application/json' -d '{"vin":'
# {"status": 400, "message": "Malformed JSON: Expecting value", "errors": []}

# Invalid attributes → 422, all listed at once
curl -X POST http://127.0.0.1:8000/vehicle -H 'Content-Type: application/json' \
  -d '{"vin": "abc", "manufacturer_name": "Honda", "description": "Sedan", "horse_power": "240",
       "model_name": "Accord", "model_year": 2023, "purchase_price": 25999.99,
       "fuel_type": "Gasoline", "color": "red"}'
# {"status": 422, "message": "Validation failed", "errors": [
#   {"field": "vin", "message": "VIN must be 17 characters: digits and letters except I, O, Q"},
#   {"field": "horse_power", "message": "Input should be a valid integer"},
#   {"field": "color", "message": "Extra inputs are not permitted"}]}

# Unknown VIN → 404
curl http://127.0.0.1:8000/vehicle/1HGCM82633A004352
# {"status": 404, "message": "Vehicle 1HGCM82633A004352 not found", "errors": []}
```
