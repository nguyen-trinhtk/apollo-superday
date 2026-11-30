# Layers

```mermaid
flowchart LR
    Client -->|HTTP + JSON| Router[routers/vehicle.py]
    Router -->|validate body| Schemas[schemas/vehicle.py]
    Router -->|Depends get_db| Session[database.py<br/>Session]
    Router --> CRUD[crud/vehicle.py]
    CRUD --> Model[models/vehicle.py]
    CRUD --> Session
    Session --> Engine[Engine] --> DB[(vehicles.db)]
```
