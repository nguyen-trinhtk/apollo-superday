import re
from datetime import date
from decimal import Decimal
from typing import Annotated, Any

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field, field_serializer

VIN_PATTERN = re.compile(r"[A-HJ-NPR-Z0-9]{17}")  # VIN is 17-char, no I, O, Q (ISO 3779)
FIRST_MODEL_YEAR = 1886  # first production automobile
MAX_HORSE_POWER = 10_000


# --- Validators ---
def _check_vin(vin: str) -> str:
    """Uppercase VIN, 17 chars of ASCII chars/digits (except I,O,Q)"""
    if not (vin.isascii() and VIN_PATTERN.fullmatch(vin.upper())):
        raise ValueError("VIN must be 17 characters: digits and letters except I, O, Q")
    return vin.upper()


def _check_model_year(year: int) -> int:
    """1886 <= model_year <= this_year + 1"""
    latest = date.today().year + 1  # for early sales
    if not FIRST_MODEL_YEAR <= year <= latest:
        raise ValueError(f"Model year must be between {FIRST_MODEL_YEAR} and {latest}")
    return year


def _require_json_number(value: Any) -> Any:
    """Decimal: accept JSON numbers only"""
    if isinstance(value, bool) or not isinstance(value, int | float | Decimal):
        raise ValueError("Input should be a number")  # field name comes from the error's loc
    return value


# --- Field types ---
Vin = Annotated[str, AfterValidator(_check_vin)]
NonEmptyStr = Annotated[str, Field(min_length=1)]
ModelYear = Annotated[int, AfterValidator(_check_model_year)]
Price = Annotated[
    Decimal,
    BeforeValidator(_require_json_number),
    Field(strict=False, ge=0, max_digits=12, decimal_places=2),  # matches Numeric(12, 2)
]


# --- Models ---
class VehicleBase(BaseModel):
    """Fields shared by request and response bodies"""

    # no type coercion ("300" not allowed as int)
    # forbid: unknown fields are errors
    model_config = ConfigDict(strict=True, extra="forbid", str_strip_whitespace=True)
    vin: Vin
    manufacturer_name: NonEmptyStr
    description: NonEmptyStr
    horse_power: Annotated[int, Field(gt=0, le=MAX_HORSE_POWER)]
    model_name: NonEmptyStr
    model_year: ModelYear
    purchase_price: Price
    fuel_type: NonEmptyStr


class VehicleCreate(VehicleBase):
    """POST /vehicle body"""


class VehicleUpdate(VehicleBase):
    """PUT /vehicle/{vin} body: full representation"""


class VehicleRead(VehicleBase):
    """Build JSON from Vehicle database row"""

    model_config = ConfigDict(from_attributes=True)
    id: int  # send in responses

    # Parse price as decimal number (not string)
    @field_serializer("purchase_price", when_used="json")
    def _price_as_number(self, price: Decimal) -> float:
        return float(price)
