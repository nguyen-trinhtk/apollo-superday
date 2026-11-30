from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleCreate, VehicleUpdate


# --- Errors ---
class DuplicateVinError(Exception):
    """Vehicle with this VIN already exists"""


# --- Reads ---
def list_vehicles(db: Session) -> Sequence[Vehicle]:
    """List all vehicles (sorted by system ID)"""
    return db.scalars(select(Vehicle).order_by(Vehicle.id)).all()


def get_vehicle(db: Session, vin: str) -> Vehicle | None:
    """Case-insensitive lookup"""
    return db.scalar(select(Vehicle).where(Vehicle.vin == vin.upper()))


# --- Writes ---
def create_vehicle(db: Session, data: VehicleCreate) -> Vehicle:
    """Create a new vehicle and insert to database"""
    vehicle = Vehicle(**data.model_dump())
    db.add(vehicle)
    try:
        db.commit()  # reject duplicated VINs
    except IntegrityError as e:
        db.rollback()
        raise DuplicateVinError(vehicle.vin) from e
    return vehicle


def update_vehicle(db: Session, vehicle: Vehicle, data: VehicleUpdate) -> Vehicle:
    """Update vehicle's details"""
    for field, value in data.model_dump().items():
        setattr(vehicle, field, value)
    db.commit()
    return vehicle


def delete_vehicle(db: Session, vehicle: Vehicle) -> None:
    """Delete vehicle"""
    db.delete(vehicle)
    db.commit()
