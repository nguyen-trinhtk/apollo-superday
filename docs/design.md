# Design

This document covers the current design decisions and how to extend the service.

For architectural diagrams, see [layers](diagrams/layers.md), [data model](diagrams/data-model.md) and [request flow](diagrams/request-flow.md).

## Table of Contents

- [Design decisions](#design-decisions)
  - [Data](#data)
  - [Validation](#validation)
  - [Endpoints](#endpoints)
  - [Errors](#errors)
  - [Testing](#testing)
  - [CI and hosting](#ci-and-hosting)
- [How to extend](#how-to-extend)

## Design decisions

### Data

- `id`: auto-increment system key
- `vin`: unique, stored uppercase for indexed case-insensitive lookup
- `purchase_price`: `Numeric(12, 2)` to avoid float rounding, returned as a JSON number
- Tables: created on startup (no migrations yet)

### Validation

For all field rules, see [API reference](api.md).
- Types: strict, with unknown fields rejected, so client bugs fail early
- VIN: ISO 3779, ASCII-checked before uppercasing (`"ß".upper()` is `"SS"`)
- `horse_power`: capped at 10,000 (larger values overflowed SQLite and caused a `500`)

### Endpoints

- Duplicate VIN: `409`, enforced by the unique index (safe under concurrent requests)
- `PUT`: replaces the whole vehicle, `404` for an unknown VIN
- `PUT` VIN mismatch: `422`, checked after the `404` (VIN can't be changed)
- Impossible path VIN (e.g. `/vehicle/abc`): `404` rather than `422`, since no such vehicle can exist

### Errors

- Body: one shared shape (`status`, `message`, `errors`), also documented in OpenAPI
- `400`: body is not a JSON object
- `422`: every invalid field at once, by field name
- Unknown route and `405`: same shared body
- `405` `Allow` header: every supported method (Starlette only listed the first)
- `500`: generic message, details only logged

### Testing

- Unit tests: every schema rule
- Component tests: one case per rule type
- Database: fresh in-memory SQLite per test (`StaticPool`)
- Setup: patches `engine` and `SessionLocal` instead of `dependency_overrides`, so the real startup runs
- Error tests: shared body, and no data changed

### CI and hosting

- CI: same `make` targets as a local run
- Python version: pinned once, in `.python-version`
- Host: Render, since it runs servers (GitHub Pages can't) and has a free tier (Heroku doesn't)
- Deploys: `main` only, after CI passes, with `GET /vehicle` as the health check
- Free tier limits: see [Deployment](../README.md#deployment)

## How to extend

- **Add a field**
    - `models/vehicle.py`: new column
    - `schemas/vehicle.py`: new field with its rules in `VehicleBase`
    - Tests: cases for the new rules
    - Note: need to delete `vehicles.db` to recreate it.
- **Add an endpoint**
    - `crud/`: DB logic
    - `routers/`: route, with errors raised as `HTTPException` and listed in `responses=`
- **Add a resource**
    - New modules: model, schema, crud and router
    - `main.py`: router registered with `app.include_router`
    - Model: imported before startup, so `create_all` creates its table
- **Switch database**
    - `DATABASE_URL`: new URL (e.g. `postgresql+psycopg://user:pass@host/db`)
    - Add driver to `pyproject.toml` as dependency.

For further improvement ideas, see [Future improvements](../README.md#future-improvements).
