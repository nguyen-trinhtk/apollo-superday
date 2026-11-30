# Request flow: `POST /vehicle`

```mermaid
sequenceDiagram
    actor Client
    participant API as FastAPI (main.py)
    participant Err as errors.py
    participant Router as routers
    participant CRUD as crud
    participant DB as Session/SQLite
    Client->>API: POST /vehicle {json}
    API->>API: parse JSON, validate VehicleCreate
    alt not a JSON object
        API->>Err: RequestValidationError
        Err-->>Client: 400 ErrorResponse
    else fields invalid
        API->>Err: RequestValidationError
        Err-->>Client: 422 ErrorResponse (one entry per field)
    else valid
        API->>Router: VehicleCreate (VIN uppercased) + Session (get_db)
        Router->>CRUD: create_vehicle(db, data)
        CRUD->>DB: INSERT, COMMIT
        alt VIN already exists
            DB-->>CRUD: IntegrityError (unique index)
            CRUD->>DB: ROLLBACK
            CRUD-->>Router: DuplicateVinError
            Router->>Err: HTTPException 409
            Err-->>Client: 409 ErrorResponse
        else ok
            DB-->>CRUD: row with new id
            CRUD-->>Router: Vehicle
            Router-->>Client: 201 VehicleRead
        end
    end
    Note over API,DB: get_db closes the Session after the response
```
