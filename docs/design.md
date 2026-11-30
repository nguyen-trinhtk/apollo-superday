# Design

For maintainers: how the code is laid out, why it works the way it does, and how to extend it.

## Architecture

```
Client → main.py (FastAPI) → routers/ (HTTP) → crud/ (DB operations) → models/ (ORM) → SQLite
             ├─ schemas/ validates request bodies and shapes responses
             └─ errors.py turns every exception into the shared error body
```

- **routers** map HTTP to calls: status codes, 404 and 409. They don't touch SQL.
- **crud** knows nothing about HTTP. It returns `None` for a missing vehicle and raises `DuplicateVinError` on a duplicate VIN.
- **database.py** opens one session per request (`get_db`), with one commit per write.

Diagrams (Mermaid, rendered on GitHub):
- [Layers](diagrams/layers.md)
- [Data shapes (UML)](diagrams/data-model.md)
- [Request flow for `POST /vehicle`](diagrams/request-flow.md)

## Project structure

```
(root)/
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
├── docs/                      # API reference, design, test cases, diagrams, plan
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

**Data**
- `id` is the system identifier (auto-increment). `vin` is the client identifier, with a unique index.
- VINs are stored uppercase, so a case-insensitive lookup is a plain equality on an indexed column and works on any database.
- `purchase_price` is `Numeric(12, 2)` in the database and `Decimal` in Python, so there is no float rounding. It is returned as a JSON number.
- SQLAlchemy keeps the database swappable: changing `DATABASE_URL` is enough. Tables are created on startup, with no migrations yet.

**Validation**
- Types are strict and unknown fields are rejected, so client bugs fail loudly instead of being coerced.
- VINs follow ISO 3779 and must be ASCII. Without the ASCII check, `"ß".upper()` is `"SS"`, which can turn 16 characters into 17.
- `horse_power` is capped at 10,000. Larger values overflowed SQLite's 64-bit integer and returned a 500.

**HTTP semantics**
- `PUT` replaces all attributes, so every field is required. It can't change the VIN: a body VIN that differs from the path VIN returns 422.
- `PUT` on an unknown VIN returns 404, because only `POST` creates. The 404 check runs before the VIN-mismatch check.
- A duplicate VIN on `POST` returns 409. The unique index enforces it (`IntegrityError` → rollback), so it holds under concurrent requests.
- A path VIN that can't be valid (`/vehicle/abc`) returns 404 rather than 422, since no such vehicle can exist.

**Errors**
- 400 means the body can't be read as a vehicle object. 422 means it is an object with invalid attributes, and every invalid field is listed in one response.
- `errors[].field` is the attribute name (`horse_power`), not FastAPI's location path (`["body", "horse_power"]`).
- Framework errors (unknown route, 405) use the same body. A 500 never leaks internals.

**Testing**
- Component tests run against a fresh in-memory SQLite database per test, so `vehicles.db` is never touched.
- They patch the app's engine instead of overriding dependencies, so the real startup and `get_db` run.

**CI and hosting**
- CI runs the same `make` targets as a local checkout, so a green local run predicts a green CI run.
- The Python version is pinned once, in `.python-version`, which both GitHub Actions and Render read.
- Render is the host because the app needs a running server (GitHub Pages is static only) and Render has a free tier (Heroku doesn't).
- Render deploys a commit only after its CI checks pass (`autoDeployTrigger: checksPass`), so a red build never goes live. The health check hits `GET /vehicle`, which also exercises the database.
- The free tier's disk is ephemeral, so data resets on restart. Persistent data would need Render Postgres via `DATABASE_URL`.

## How to extend

- **Add a vehicle field:** add the column in `models/vehicle.py` and the field with its rules in `VehicleBase` (`schemas/vehicle.py`), then add tests. With no migrations yet, delete `vehicles.db` so it's recreated.
- **Add an endpoint:** put the DB logic in `crud/` (no HTTP) and the route in `routers/`. Raise `HTTPException` for errors and list them in `responses={...: ERROR}` for OpenAPI. The shared error body applies automatically.
- **Add a resource:** create its model, schemas, crud and router modules. Register the router in `main.py` with `app.include_router(...)`. Make sure the model is imported before startup so `create_all` creates its table.
- **Switch database:** set `DATABASE_URL` (for example `postgresql+psycopg://user:pass@host/db`) and add the driver to `dependencies` in `pyproject.toml`.
- **Next steps for production:** Alembic migrations, pagination on `GET /vehicle`, authentication, and a Dockerfile.
