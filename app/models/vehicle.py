from decimal import Decimal

from sqlalchemy import Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, validates

from app.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    # System's identifier
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    # Client side's identifier (stored uppercase)
    vin: Mapped[str] = mapped_column(String, unique=True, index=True)

    # Vehicle's details
    manufacturer_name: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(String)
    horse_power: Mapped[int]
    model_name: Mapped[str] = mapped_column(String)
    model_year: Mapped[int]
    purchase_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))  # 12 digits, 2 decimal
    fuel_type: Mapped[str] = mapped_column(String)

    @validates("vin")
    def _normalize_vin(self, _key: str, vin: str) -> str:
        """Uppercase VIN before write"""
        return vin.upper()
