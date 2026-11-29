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
- [ ] `config.py`: settings (`DATABASE_URL`)
- [ ] `database.py`: engine, session, `get_db()`
- [ ] `models/vehicle.py`: `Vehicle` table with a unique VIN
- [ ] Tables created on startup

**Deliverable:** `make run` starts the app and creates the SQLite file.

### 2. Schemas + unit tests
- [ ] `schemas/vehicle.py`: create, update and read schemas with validation
- [ ] `tests/test_vehicle_schema.py`

**Deliverable:** schema unit tests pass.

### 3. CRUD + routes
- [ ] `crud/vehicle.py`: list, get, create, update, delete
- [ ] `routers/vehicle.py`: all 5 endpoints with the status codes from the spec
- [ ] VIN lookup ignores case

**Deliverable:** every endpoint works when called with curl.

### 4. Error handling
- [ ] `400` for an unparseable body, `422` for invalid fields
- [ ] `404` for an unknown VIN
- [ ] One JSON error shape for all errors

**Deliverable:** each error case returns the right status and a JSON body.

### 5. Component tests
- [ ] `tests/conftest.py`: in-memory SQLite, `TestClient`
- [ ] `tests/test_vehicle_api.py`: success and error cases for each endpoint
- [ ] `docs/test-case.md`: test case checklist
- [ ] Line coverage check

**Deliverable:** `make test` passes.

### 6. Docs + submission
- [ ] README: setup, run, test, curl examples, design decisions, how to extend
- [ ] A fresh clone builds, passes tests and runs
- [ ] Pushed to a public GitHub repo
- [ ] Maybe UML or architectural diagrams

**Deliverable:** a public repo that runs on localhost by following the README.

## Stretch
- [ ] GitHub Actions CI
- [ ] Dockerfile
- [ ] Coverage threshold
