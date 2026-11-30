# Layers

Each layer only calls the one to its right. `crud` knows nothing about HTTP, and routers never touch SQL. Every error, whether raised by FastAPI or by a router, goes through `errors.py` and comes back in the same JSON shape.

```mermaid
flowchart LR
    Client -->|HTTP + JSON| App[main.py<br/>FastAPI app]
    App -->|validate body| Schemas[schemas/vehicle.py]
    App -->|call endpoint| Router[routers/vehicle.py]
    Router -->|Depends get_db| Session[database.py<br/>Session]
    Router --> CRUD[crud/vehicle.py]
    CRUD --> Model[models/vehicle.py]
    CRUD --> Session
    Session --> Engine[Engine] --> DB[(vehicles.db)]
    App -. exceptions .-> Errors[errors.py<br/>handlers]
    Errors -->|"{status, message, errors}"| Client
```
