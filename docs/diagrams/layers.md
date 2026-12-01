# Layers

This document conveys the different layers of this app, which is designed following the two main principles:

- **Single-responsibility abstractions**: Each layer has one responsibility (SRP) and only calls layers to its next layer (so, e.g., Routers never calls SQL, and `crud` doesn't interface with HTTP).

- **Error handling**: Every error from any module goes through `errors.py`, then propagates back to the client in the same JSON shape (dotted arrow).

## Diagram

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
