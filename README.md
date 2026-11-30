# Apollo Superday Project

A CRUD web service for `Vehicle` records, keyed by VIN. Built with Python 3.12, FastAPI, Pydantic, SQLAlchemy and SQLite, and tested with pytest.

## Quick start

Requires Python 3.12+ (`brew install python@3.12`) and `make`.

```bash
git clone https://github.com/nguyen-trinhtk/apollo-superday.git
cd apollo-superday
make install    # creates .venv and installs dependencies
make run        # serves on http://127.0.0.1:8000, interactive docs at /docs
make test       # runs all tests (make coverage adds line coverage)
```

Other targets are `lint`, `format` and `clean`. The database is set by `DATABASE_URL`, which defaults to `sqlite:///./vehicles.db`. Set it in the environment or in a `.env` file (see `.env.example`).

## API

| Method | URI | Success | Description |
|---|---|---|---|
| `GET` | `/vehicle` | `200` | List all vehicles |
| `POST` | `/vehicle` | `201` | Create a vehicle |
| `GET` | `/vehicle/{vin}` | `200` | Get a vehicle by VIN (any case) |
| `PUT` | `/vehicle/{vin}` | `200` | Replace a vehicle's attributes |
| `DELETE` | `/vehicle/{vin}` | `204` | Delete a vehicle |

Errors return `400` for an unparseable body, `404` for an unknown VIN, `409` for a duplicate VIN and `422` for invalid fields. All errors share one body: `{"status", "message", "errors": [{"field", "message"}]}`.

```bash
curl -X POST http://127.0.0.1:8000/vehicle -H 'Content-Type: application/json' \
  -d '{"vin": "1HGCM82633A004352", "manufacturer_name": "Honda", "description": "Sedan",
       "horse_power": 240, "model_name": "Accord", "model_year": 2023,
       "purchase_price": 25999.99, "fuel_type": "Gasoline"}'
```

## Docs

- [API reference](docs/api.md): field rules, every status code, curl examples
- [Design](docs/design.md): architecture, design decisions, how to extend
- [Test cases](docs/test-case.md): test modules and every case covered
- [Diagrams](docs/diagrams/): layers, UML, request flow
- [Requirements](docs/requirements.md) and [plan](docs/plan.md)
