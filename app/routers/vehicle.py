from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.crud import vehicle as crud
from app.database import get_db
from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleCreate, VehicleRead, VehicleUpdate

router = APIRouter(prefix="/vehicle", tags=["vehicle"])
DbSession = Annotated[Session, Depends(get_db)]


def _get_or_404(db: Session, vin: str) -> Vehicle:
    """Helper for retrieving vehicle via CRUD"""
    vehicle = crud.get_vehicle(db, vin)
    if vehicle is None:
        # Not found
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Vehicle {vin.upper()} not found")
    return vehicle


@router.get("", response_model=list[VehicleRead])
def list_vehicles(db: DbSession):
    """Get all vehicles"""
    return crud.list_vehicles(db)


@router.post("", response_model=VehicleRead, status_code=status.HTTP_201_CREATED)
def create_vehicle(data: VehicleCreate, db: DbSession):
    """Create a new vehicle"""
    try:
        return crud.create_vehicle(db, data)
    except crud.DuplicateVinError as e:
        """Existence conflict"""
        raise HTTPException(status.HTTP_409_CONFLICT, f"Vehicle {data.vin} already exists") from e


@router.get("/{vin}", response_model=VehicleRead)
def get_vehicle(vin: str, db: DbSession):
    """Get vehicle by VIN"""
    return _get_or_404(db, vin)


@router.put("/{vin}", response_model=VehicleRead)
def update_vehicle(vin: str, data: VehicleUpdate, db: DbSession):
    """Update vehicle's details"""
    vehicle = _get_or_404(db, vin)
    if data.vin != vehicle.vin:  # VIN can't be changed
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            f"Body VIN {data.vin} does not match path VIN {vehicle.vin}",
        )
    return crud.update_vehicle(db, vehicle, data)


@router.delete("/{vin}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vehicle(vin: str, db: DbSession) -> None:
    """Delete vehicle"""
    crud.delete_vehicle(db, _get_or_404(db, vin))
