from pydantic import BaseModel


class FieldError(BaseModel):
    """One invalid attribute"""

    field: str
    message: str


class ErrorResponse(BaseModel):
    """Body of every error response"""

    status: int
    message: str
    errors: list[FieldError] = []  # filled for 422 only
