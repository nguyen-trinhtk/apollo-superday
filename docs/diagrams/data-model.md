# Data model (UML)

This diagram shows how a vehicle is represented in the database and in the API:

- **`Vehicle`** (`models/vehicle.py`): the database table
- **`VehicleCreate` / `VehicleUpdate`** (`schemas/vehicle.py`): `POST` and `PUT` request bodies (fields + rules from `VehicleBase`)
- **`VehicleRead`** (`schemas/vehicle.py`): response body (shared fields + `id`)
- **`ErrorResponse`** (`schemas/error.py`): error body (one `FieldError` per invalid field)

## Diagram

```mermaid
classDiagram
    direction LR
    class Vehicle {
        <<ORM: vehicles>>
        +int id PK
        +str vin UNIQUE
        +str manufacturer_name
        +str description
        +int horse_power
        +str model_name
        +int model_year
        +Decimal purchase_price
        +str fuel_type
    }
    class VehicleBase {
        <<Pydantic>>
        +str vin
        +... 7 other fields
    }
    class VehicleCreate
    class VehicleUpdate
    class VehicleRead {
        +int id
    }
    class ErrorResponse {
        <<Pydantic>>
        +int status
        +str message
        +list~FieldError~ errors
    }
    class FieldError {
        <<Pydantic>>
        +str field
        +str message
    }
    VehicleBase <|-- VehicleCreate
    VehicleBase <|-- VehicleUpdate
    VehicleBase <|-- VehicleRead
    VehicleRead ..> Vehicle : built from (from_attributes)
    ErrorResponse o-- FieldError
```
