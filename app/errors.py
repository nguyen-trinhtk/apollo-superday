import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.routing import Match

from app.schemas.error import ErrorResponse, FieldError

logger = logging.getLogger(__name__)
VALUE_ERROR_PREFIX = "Value error, "  # Prefix for Pydantic error message
HTTP_METHODS = ("DELETE", "GET", "POST", "PUT")  # allowed methods


# --- Helpers ---
def _error_response(
    status_code: int, message: str, errors: list[FieldError] | None = None, headers=None
) -> JSONResponse:
    """Build common JSON error body"""
    body = ErrorResponse(status=status_code, message=message, errors=errors or [])
    return JSONResponse(body.model_dump(), status_code=status_code, headers=headers)


def _is_unparseable(error: dict[str, Any]) -> bool:
    """Broken JSON/body isn't an object (missing, array, string, null...)"""
    return error["type"] == "json_invalid" or tuple(error["loc"]) == ("body",)


def _field_error(error: dict[str, Any]) -> FieldError:
    """Build FieldError from Pydantic/FastAPI error"""
    loc = error["loc"][1:] if error["loc"][0] == "body" else error["loc"]
    return FieldError(
        field=".".join(str(part) for part in loc),
        message=error["msg"].removeprefix(VALUE_ERROR_PREFIX),
    )


# --- Error handlers ---
async def _validation_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
    """Validation error - not a vehicle: 400, else: 422"""
    errors = exc.errors()
    unparseable = next((e for e in errors if _is_unparseable(e)), None)
    if unparseable is not None:
        if unparseable["type"] == "json_invalid":
            reason = f"Malformed JSON: {unparseable['ctx']['error']}"
        else:
            reason = "Request body must be a JSON object"
        return _error_response(status.HTTP_400_BAD_REQUEST, reason)
    return _error_response(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "Validation failed",
        [_field_error(e) for e in errors],
    )


async def _http_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """HTTP errors like 404, 405, 409"""
    headers = exc.headers
    if exc.status_code == 405:
        # List of allowed methods
        allowed = [
            method
            for method in HTTP_METHODS
            if any(
                r.matches({**request.scope, "method": method})[0] == Match.FULL
                for r in request.app.routes
            )
        ]
        # Join allowed methods in header
        headers = {**(headers or {}), "Allow": ", ".join(allowed)}
    return _error_response(exc.status_code, str(exc.detail), headers=headers)


async def _unhandled_handler(_request: Request, exc: Exception) -> JSONResponse:
    """Unhandled error: 500 (w/o leaking internals)"""
    logger.exception("Unhandled error", exc_info=exc)
    return _error_response(status.HTTP_500_INTERNAL_SERVER_ERROR, "Internal server error")


def register_error_handlers(app: FastAPI) -> None:
    """Register error handler into app"""
    app.add_exception_handler(RequestValidationError, _validation_handler)
    app.add_exception_handler(StarletteHTTPException, _http_handler)
    app.add_exception_handler(Exception, _unhandled_handler)  # Any other exceptions
