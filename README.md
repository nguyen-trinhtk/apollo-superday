# Apollo Superday Project

A CRUD web service for managing `Vehicle` records.

## Tech Stack

| Layer | Choice |
|---|---|
| Language | Python 3.12 |
| API | FastAPI + Pydantic |
| Database | SQLite + SQLAlchemy |
| Testing | pytest |

## Project Structure

```
(root)/
├── app/
│   ├── __init__.py
│   ├── main.py                # app setup, router include, exception handlers
│   ├── config.py              # Settings (DATABASE_URL)
│   ├── database.py            # engine, SessionLocal, Base, get_db()
│   ├── models/
│   │   ├── __init__.py
│   │   └── vehicle.py         # Vehicle ORM model
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── vehicle.py         # VehicleBase, VehicleCreate, VehicleUpdate, VehicleRead, ErrorResponse
│   ├── crud/
│   │   ├── __init__.py
│   │   └── vehicle.py         # DB operations
│   └── routers/
│       ├── __init__.py
│       └── vehicle.py         # /vehicle endpoints
├── docs/
│   ├── requirements.md        # exercise requirements
│   └── plan.md                # implementation plan
├── tests/
│   ├── __init__.py
│   ├── conftest.py            # in-memory SQLite + TestClient fixtures
│   ├── test_vehicle_api.py    # component tests (endpoints, status codes)
│   └── test_vehicle_schema.py # unit tests (validation rules)
├── .env.example               # config template (.env is gitignored)
├── .gitignore
├── pyproject.toml
└── README.md
```

## API

| Method | URI | Success | Description |
|---|---|---|---|
| `GET` | `/vehicle` | `200 OK` | List all vehicles |
| `POST` | `/vehicle` | `201 Created` | Create a vehicle |
| `GET` | `/vehicle/{vin}` | `200 OK` | Get a vehicle by VIN |
| `PUT` | `/vehicle/{vin}` | `200 OK` | Update a vehicle |
| `DELETE` | `/vehicle/{vin}` | `204 No Content` | Delete a vehicle |

Errors: `400` for unparseable JSON, `422` for validation failures, `404` for unknown VIN.

## Setup

_TBD_

## Running Tests

```bash
make test       # all tests
make coverage   # tests + line coverage of app/ (currently 100%)
```

| Module | Type | Description |
|---|---|---|
| `tests/test_vehicle_schema.py` | Unit | Covers every validation rule on the Pydantic schemas |
| `tests/test_vehicle_api.py` | Component | Covers every endpoint over HTTP (status codes, bodies, stored state, error shape) |

Since component tests run against a fresh in-memory SQLite database per test, `vehicles.db` is never touched. 

Full list of test cases is in [docs/test-case.md](docs/test-case.md).
