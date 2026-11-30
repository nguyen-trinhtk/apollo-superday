# Data shapes (UML)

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
    }
    VehicleBase <|-- VehicleCreate
    VehicleBase <|-- VehicleUpdate
    VehicleBase <|-- VehicleRead
    VehicleRead ..> Vehicle : built from (from_attributes)
```
