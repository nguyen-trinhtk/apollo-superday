# Design

This document is for maintainers. It covers the code layout, the design decisions, and how to extend the service.

## Table of Contents

- [Architecture](#architecture)
- [Project structure](#project-structure)
- [Design decisions](#design-decisions)
  - [Data](#data)
  - [Validation](#validation)
  - [Endpoints](#endpoints)
  - [Errors](#errors)
  - [Testing](#testing)
  - [CI and hosting](#ci-and-hosting)
- [How to extend](#how-to-extend)

## Architecture

A request goes through the following layers:
```
Client → main.py (FastAPI) → routers/ (HTTP) → crud/ (DB operations) → models/ (ORM) → SQLite
             ├─ schemas/ validates request bodies and shapes responses
             └─ errors.py turns every exception into the shared error body
```

- `routers/` handle HTTP (status codes, including `404` and `409`) and never touch SQL.
- `crud/` handles DB operations and knows nothing about HTTP. It returns `None` for a missing vehicle, and raises `DuplicateVinError` for a duplicate VIN.
- `database.py` opens one session per request (`get_db`), and `crud/` commits once per write.

For diagrams, see [layers](diagrams/layers.md), [data model](diagrams/data-model.md) and [request flow](diagrams/request-flow.md).

## Project structure

```
apollo-superday/
├── app/
│   ├── main.py                # app setup: lifespan (creates tables), error handlers, router
│   ├── config.py              # Settings (DATABASE_URL)
│   ├── database.py            # engine, SessionLocal, Base, get_db()
│   ├── errors.py              # exception handlers → shared error body
│   ├── models/vehicle.py      # Vehicle ORM model
│   ├── schemas/vehicle.py     # VehicleCreate, VehicleUpdate, VehicleRead + validation rules
│   ├── schemas/error.py       # ErrorResponse, FieldError
│   ├── crud/vehicle.py        # DB operations
│   └── routers/vehicle.py     # /vehicle endpoints
├── docs/                      # requirements, API reference, design, test cases, diagrams, plan
├── tests/
│   ├── conftest.py            # in-memory SQLite + TestClient fixtures
│   ├── test_vehicle_schema.py # unit tests (validation rules)
│   └── test_vehicle_api.py    # component tests (endpoints over HTTP)
├── .github/workflows/ci.yml   # CI: lint + tests with coverage on push/PR to main
├── .env.example               # config template (.env is gitignored)
├── .python-version            # Python 3.12, read by CI and Render
├── Makefile
├── pyproject.toml
└── render.yaml                # Render Blueprint (free web service)
```

## Design decisions

### Data

- `id` is the system identifier (auto-increment), and `vin` is the client identifier (unique index).
- VINs are uppercased on input and stored that way, so a case-insensitive lookup is a plain indexed equality check (works on any database). Error messages also show the uppercase form.
- `purchase_price` is `Numeric(12, 2)` in the database and `Decimal` in Python, so there is no float rounding (SQLite has no decimal math). It is sent and returned as a JSON number.
- SQLAlchemy keeps the database swappable. Tables are created on startup (no migrations yet).

### Validation

For all field rules, see [API reference](api.md). The main decisions are:
- Types are strict (`"300"` is not an integer) and unknown fields are rejected, so client bugs fail loudly instead of being coerced.
- VINs follow ISO 3779 and must be ASCII before uppercasing. Otherwise, `"ß".upper()` becomes `"SS"` and a 16-character VIN passes as 17.
- `horse_power` is capped at 10,000, since larger values overflowed SQLite's 64-bit integer and returned `500`.
- Other rules: strings are trimmed and non-empty, `horse_power` is positive, `model_year` is 1886 to next year, and `purchase_price` is non-negative with at most 12 digits and 2 decimals (matching its column).

### Endpoints

- `GET /vehicle` is ordered by `id`, and `DELETE` returns `204` with an empty body.
- Responses use `response_model=VehicleRead`, which adds `id`.
- `POST` with an existing VIN returns `409` (the body is valid, but conflicts with stored data). The unique index enforces this (`IntegrityError`, then rollback), so it is safe under concurrent requests.
- `PUT` replaces the whole vehicle, so all fields (including `vin`) are required. Per the spec, it only updates existing vehicles, so an unknown VIN returns `404`.
- `PUT` can't change the VIN. A body VIN that differs from the path returns `422`. The router checks this after the `404` check, and raises `RequestValidationError` so the error body matches schema errors.
- An impossible path VIN (e.g. `/vehicle/abc`) returns `404` rather than `422`, since no vehicle can match it.

### Errors

Every error uses one body: `{"status", "message", "errors": [{"field", "message"}]}`. Routes list their errors in `responses=`, so they appear in the OpenAPI docs.

- **`400`**: the body can't be read as a vehicle (broken JSON, non-object JSON like `[1]` or `null`, empty, or not sent as JSON). Broken JSON returns `Malformed JSON: <reason>`.
- **`422`**: the body is an object with invalid fields. `errors` lists all of them at once (and is empty for other statuses). `field` is the field name (`horse_power`), not FastAPI's path (`["body", "horse_power"]`), and Pydantic's `Value error, ` prefix is stripped.
- **Framework errors** (unknown route, `405`): same body, headers kept. The `405` `Allow` header is rebuilt to list all supported methods (RFC 9110), since Starlette only listed the first. It probes each method with `route.matches()`, because FastAPI 0.165 nests included routers.
- **`500`**: returns `Internal server error`. Details are logged, never returned.

### Testing

- Unit tests cover every schema rule. Component tests use one case per rule type, to check the HTTP mapping.
- Each component test gets a fresh in-memory SQLite database (`StaticPool`, shared across `TestClient` threads), so `vehicles.db` is never touched.
- Tests patch the app's `engine` and `SessionLocal` (not `dependency_overrides`), so the real startup and `get_db` run.
- Error tests check the shared body, and that failed writes leave the data unchanged.
- Tests pass with `pytest -W error` (using `HTTP_422_UNPROCESSABLE_CONTENT` and `httpx2` to avoid deprecation warnings).
- `make coverage` reports line coverage, with no threshold yet.

### CI and hosting

- CI is one GitHub Actions job running the same `make` targets as local (`install`, `lint`, `coverage`), so a green local run predicts a green CI run. Pip is cached on `pyproject.toml`.
- Python is pinned once in `.python-version`, read by both GitHub Actions and Render (Render's `PYTHON_VERSION` would need a full `x.y.z`).
- Render hosts the app, since it needs a running server (GitHub Pages is static only) and has a free tier (Heroku doesn't). The service name `apollo-superday` sets the URL (Render adds a suffix if taken).
- Render deploys only after CI passes (`autoDeployTrigger: checksPass`, replacing the deprecated `autoDeploy`). It skips commits with no checks, so CI must run on `main`. The health check (`GET /vehicle`) confirms the app and database are up before traffic switches.
- On the free tier, the service takes about 1 minute to wake after 15 minutes idle, and data resets on restart (ephemeral disk). Persistent data would need Render Postgres via `DATABASE_URL`.

## How to extend

- **Add a field**: add the column in `models/vehicle.py` and the field with its rules in `VehicleBase` (`schemas/vehicle.py`), then add tests. Delete `vehicles.db` so it gets recreated (no migrations yet).
- **Add an endpoint**: put DB logic in `crud/` and the route in `routers/`. Raise `HTTPException` for errors and list them in `responses=` (the shared error body applies automatically).
- **Add a resource**: create its model, schema, crud and router, then register the router in `main.py` (`app.include_router`). Import the model before startup, so `create_all` creates its table.
- **Switch database**: set `DATABASE_URL` (e.g. `postgresql+psycopg://user:pass@host/db`) and add the driver to `pyproject.toml`.

Next steps for production: Alembic migrations, pagination and authentication.
