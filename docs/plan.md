# Implementation Plan

Checkpoints in build order. Design decisions are made as they come up and recorded in the README.

## A. Tech stack

- **Python + FastAPI:** App backend (with routing, type-checking and docs generation)
    - **Ruff:** Linting & formatting Python code
- **Uvicorn:** ASGI server to run the app
- **Pydantic:** Data validation framework that returns all error fields (instead of just first error). Good for 422.
- **SQLite:** Lightweight SQL database that comes with Python (to avoid heavy setup). Chose SQL rather than NoSQL since vehicle classes are already structured.
- **SQLAlchemy:** Object-relational mapper (ORM) for easy-switch to other SQL databases (like Postgres, MySQL, etc.) when scale.
- **pytest + TestClient:** pytest for unit-testing, and TestClient for endpoint testing w/o server.

## B. Roadmap

### 0. Tooling
- [x] `pyproject.toml` with runtime and dev dependencies
- [x] `Makefile`: `install`, `run`, `test`, `lint`
- [x] `.env.example`

**Deliverable:** `make install && make test` runs (an empty suite is fine).

### 1. Data layer
- [x] `config.py`: settings (`DATABASE_URL`)
- [x] `database.py`: engine, session, `get_db()`
- [x] `models/vehicle.py`: `Vehicle` table with a unique VIN
- [x] Tables created on startup

**Deliverable:** `make run` starts the app and creates the SQLite file.

### 2. Schemas + unit tests
- [x] `schemas/vehicle.py`: create, update and read schemas with validation
- [x] `tests/test_vehicle_schema.py`

**Deliverable:** schema unit tests pass.

### 3. CRUD + routes
- [x] `crud/vehicle.py`: list, get, create, update, delete
- [x] `routers/vehicle.py`: all 5 endpoints with the status codes from the spec
- [x] VIN lookup ignores case

**Deliverable:** every endpoint works when called with curl.

### 4. Error handling
- [x] `400` for an unparseable body, `422` for invalid fields
- [x] `404` for an unknown VIN
- [x] One JSON error shape for all errors

**Deliverable:** each error case returns the right status and a JSON body.

### 5. Component tests
- [x] `tests/conftest.py`: in-memory SQLite, `TestClient`
- [x] `tests/test_vehicle_api.py`: success and error cases for each endpoint
- [x] `docs/test-case.md`: test case checklist
- [x] Line coverage check

**Deliverable:** `make test` passes.

### 6. Docs + submission
- [x] README: setup, run, test, curl examples, design decisions, how to extend
- [x] A fresh clone builds, passes tests and runs
- [ ] Pushed to a public GitHub repo
- [x] UML and architectural diagrams (`docs/diagrams/`)

**Deliverable:** a public repo that runs on localhost by following the README.

### 7. CI + hosting
- [x] `.github/workflows/ci.yml`: on push and PR to `main`, Python 3.12, `make install`, `make lint`, `make coverage`
- [x] CI status badge in README
- [ ] Host on Render's free tier (GitHub Pages only serves static sites; Heroku has no free tier)
- [x] `render.yaml`: Python 3.12 (`.python-version`), build `pip install .`, start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- [x] Auto-deploy from `main` only after CI passes (`autoDeployTrigger: checksPass`)
- [ ] README: live URL, ~1 min cold start after 15 min idle, data resets on restart (SQLite on an ephemeral disk)

**Deliverable:** CI passes on `main`, and the curl examples in `docs/api.md` work against the live URL.

## Stretch
- [ ] Dockerfile
- [ ] Coverage threshold
