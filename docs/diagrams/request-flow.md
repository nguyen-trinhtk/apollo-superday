# Request flow: `POST /vehicle`

```mermaid
sequenceDiagram
    actor Client
    participant API as FastAPI
    participant Router as routers
    participant CRUD as crud
    participant DB as Session/SQLite
    Client->>API: POST /vehicle {json}
    alt body is not valid JSON
        API-->>Client: 400 {error}
    else fields invalid
        API-->>Client: 422 {errors}
    else valid
        API->>Router: VehicleCreate + Session (get_db)
        Router->>CRUD: create(db, data)
        CRUD->>DB: INSERT (VIN uppercased), COMMIT
        alt VIN already exists
            DB-->>CRUD: IntegrityError
            CRUD-->>Router: raise
            Router-->>Client: 409 or 422 (TBD)
        else ok
            DB-->>CRUD: row with new id
            CRUD-->>Router: Vehicle
            Router-->>Client: 201 VehicleRead
        end
    end
    Note over API,DB: get_db closes the Session after the response
```
