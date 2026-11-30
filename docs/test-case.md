# Test Cases

This document includes the test cases for the Vehicle service:
- **Unit tests** (`tests/test_vehicle_schema.py`): test Pydantic schema validation rules
- **Component tests** (`tests/test_vehicle_api.py`): test API endpoints end to end over HTTP

Tests can be run with:

```bash
make test       # run tests
make coverage   # run tests + check line coverage (currently 100% of app/)
```

Component tests use a fresh in-memory SQLite database per test, hence `vehicles.db` is never modified.

## A. Unit tests (schemas)

### 1. Valid body
- [x] Create and update schemas accept a complete, well-formed vehicle

### 2. Body shape
- [x] Every error reported at once (empty object → all 8 fields; several bad fields → each listed)
- [x] Non-object body (`[]`, `[{...}]`, `"x"`, `1`, `null`) rejected

### 3. Unknown fields
- [x] Extra field (`color`) rejected
- [x] Client-sent `id` rejected
- [x] Keys are case-sensitive (`VIN` ≠ `vin`)

### 4. Missing / null
- [x] Each field required, on create and update
- [x] Each field rejects `null`

### 5. Strict types
- [x] `horse_power`, `model_year` reject `"300"`, `300.0`, `300.5`, `true`, `[]`, `{}`
- [x] VIN and text fields reject numbers, booleans, arrays, objects

### 6. VIN
VIN follows ISO 3779
- [x] Trimmed and uppercased (`" 1hgcm... "` → `"1HGCM..."`)
- [x] All digits or all letters accepted
- [x] Rejected: 16 or 18 chars, `I`/`O`/`Q` in any case, symbol, inner space, non-ASCII (`É`, `ß`, full-width digit), empty, blank

### 7. Text fields
- [x] Trimmed, inner spaces kept
- [x] Unicode accepted (`Citroën`)
- [x] Empty or whitespace-only rejected

### 8. horse_power
- [x] `1` and `10000` accepted
- [x] `0`, `-1`, `10001`, `2**63` rejected

### 9. model_year
- [x] `1886`, this year, next year accepted
- [x] `1885`, two years ahead, `0`, negative rejected

### 10. purchase_price
- [x] Accepted: `0`, `1`, `0.1` (stored exactly), `19999.5`, `1e2`, max `9999999999.99`, `Decimal`
- [x] Rejected: negative, 3+ decimals, 11+ integer digits, string, boolean, array, object, `NaN`, `±Infinity`

### 11. Raw JSON
- [x] Same rules when parsing a JSON string

### 12. Read schema
- [x] Built from an ORM row, includes `id`
- [x] Exact keys: `id` + the 8 attributes
- [x] `purchase_price` serialized as a JSON number, not a string

## B. Component tests

### 1. GET /vehicle
- [x] Empty table → `200 []`
- [x] All records, ordered by id

### 2. POST /vehicle
- [x] Valid body → `201`, body = input + integer `id`, record stored
- [x] VIN in any case, padded → stored and returned uppercase
- [x] `purchase_price` round-trips as a JSON number (`0`, `0.1`, `25999.99`, max `9999999999.99`)
- [x] Existing VIN, same or different case → `409`, store unchanged
- [x] Invalid attribute → `422` naming that field, nothing stored: bad VIN, string for int, null, out of range, unknown field, client-sent `id`
- [x] Empty object → `422` listing all 8 fields at once
- [x] `422` body: `"Validation failed"`, clean messages (no `"Value error, "` prefix)
- [x] Malformed JSON → `400 "Malformed JSON: ..."`, empty `errors`
- [x] Valid JSON that isn't an object (`[]`, `[{...}]`, `"x"`, `1`, `null`) or empty body → `400`
- [x] Non-JSON content type (`text/plain`) → `400`

### 3. GET /vehicle/{vin}
- [x] Existing VIN, any case → `200` with the record
- [x] Unknown VIN, or not a valid VIN (`abc`) → `404 "Vehicle <VIN> not found"`

### 4. PUT /vehicle/{vin}
- [x] Full valid body → `200`, same `id`, change stored; path and body VIN compared case-insensitively
- [x] Unknown VIN → `404`, also when body VIN differs (404 checked first)
- [x] Body VIN ≠ path VIN → `422` on field `vin`, store unchanged
- [x] Partial body or invalid attribute → `422`, store unchanged
- [x] Malformed JSON → `400`

### 5. DELETE /vehicle/{vin}
- [x] Existing VIN, any case → `204` with empty body, record gone, VIN can be reused
- [x] Unknown VIN → `404`

### 6. Shared error shape
- [x] Unknown route → `404`
- [x] Unsupported method → `405`, `Allow` lists every method on the path (`GET, POST` / `DELETE, GET, PUT`)
- [x] Unhandled exception → `500 "Internal server error"`, no internals leaked
- [x] Every error body is `{"status", "message", "errors"}` (checked in each error test)
