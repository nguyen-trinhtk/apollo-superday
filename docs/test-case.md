# Test Cases

This document lists the test cases for the Vehicle service:
- **Unit tests** (`tests/test_vehicle_schema.py`): Pydantic schema validation rules
- **Component tests** (`tests/test_vehicle_api.py`): API endpoints, end to end over HTTP

Tests can be run with:
```bash
make test       # run tests
make coverage   # run tests + line coverage
```

Component tests use a fresh in-memory SQLite database per test, so `vehicles.db` is never modified.

## A. Unit tests (schemas)

### 1. Valid body
- Create and update schemas accept a complete, well-formed vehicle

### 2. Body shape
- All errors are reported at once (an empty object lists all 8 fields, and several bad fields are each listed)
- Non-object bodies (`[]`, `[{...}]`, `"x"`, `1`, `null`) are rejected

### 3. Unknown fields
- Extra field (`color`) is rejected
- Client-sent `id` is rejected
- Keys are case-sensitive (`VIN` is not `vin`)

### 4. Missing / null
- Each field is required, on create and update
- Each field rejects `null`

### 5. Strict types
- `horse_power` and `model_year` reject `"300"`, `300.0`, `300.5`, `true`, `[]` and `{}`
- VIN and text fields reject numbers, booleans, arrays and objects

### 6. VIN
VINs follow ISO 3779.
- Trimmed and uppercased (`" 1hgcm... "` becomes `"1HGCM..."`)
- All digits or all letters are accepted unless rejected by the below rule.
- Rejected: 16 or 18 characters, `I`/`O`/`Q` in any case, symbols, inner spaces, non-ASCII (`É`, `ß`, full-width digits), empty, blank

### 7. Text fields
- Trimmed, with inner spaces kept
- Unicode is accepted (`Citroën`)
- Empty or whitespace-only is rejected

### 8. horse_power
- Accepted: `1`, `10000`
- Rejected: `0`, `-1`, `10001`, `2**63`

### 9. model_year
- Accepted: `1886`, this year, next year
- Rejected: `1885`, two years ahead, `0`, negative

### 10. purchase_price
- Accepted: `0`, `1`, `0.1` (stored exactly), `19999.5`, `1e2`, max `9999999999.99`, `Decimal`
- Rejected: negative, 3+ decimals, 11+ integer digits, string, boolean, array, object, `NaN`, `Infinity`, `-Infinity`

### 11. Raw JSON
- The same rules apply when parsing a JSON string

### 12. Read schema
- Built from an ORM row, and includes `id`
- Has exactly `id` and the 8 fields
- `purchase_price` is serialized as a JSON number, not a string

## B. Component tests

### 1. GET /vehicle
- Empty table returns `200` with `[]`
- All records are returned, ordered by `id`

### 2. POST /vehicle
- Valid body returns `201` with the input plus an integer `id`, and the record is stored
- VIN in any case (with padding) is stored and returned in uppercase
- `purchase_price` round-trips as a JSON number (`0`, `0.1`, `25999.99`, max `9999999999.99`)
- Existing VIN (same or different case) returns `409`, and nothing changes
- An invalid field returns `422` naming that field, and nothing is stored (bad VIN, string for int, null, out of range, unknown field, client-sent `id`)
- Empty object returns `422` listing all 8 fields
- `422` body has `"Validation failed"` and clean messages (no `"Value error, "` prefix)
- Malformed JSON returns `400` with `"Malformed JSON: ..."` and empty `errors`
- Valid JSON that isn't an object (`[]`, `[{...}]`, `"x"`, `1`, `null`), or an empty body, returns `400`
- Non-JSON content type (`text/plain`) returns `400`

### 3. GET /vehicle/{vin}
- Existing VIN (any case) returns `200` with the record
- Unknown or invalid VIN (`abc`) returns `404` with `"Vehicle <VIN> not found"`

### 4. PUT /vehicle/{vin}
- Full valid body returns `200` with the same `id`, and the change is stored (path and body VIN are compared case-insensitively)
- Unknown VIN returns `404`, even when the body VIN differs (the `404` check runs first)
- Body VIN that differs from the path VIN returns `422` on field `vin`, and nothing changes
- Partial body or invalid field returns `422`, and nothing changes
- Malformed JSON returns `400`

### 5. DELETE /vehicle/{vin}
- Existing VIN (any case) returns `204` with an empty body, the record is gone, and the VIN can be reused
- Unknown VIN returns `404`

### 6. Shared error shape
- Unknown route returns `404`
- Unsupported method returns `405`, and `Allow` lists every method on the path (`GET, POST` or `DELETE, GET, PUT`)
- Unhandled exception returns `500` with `"Internal server error"`, and no internals are leaked
- Every error body is `{"status", "message", "errors"}` (checked in each error test)
