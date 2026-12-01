from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app.errors import register_error_handlers
from app.routers import vehicle


# --- Lifespan ---
@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Create tables on startup (models are registered via imports: routers -> crud -> models)"""
    Base.metadata.create_all(bind=engine)
    yield


# --- App ---
app = FastAPI(title="Vehicle Service", lifespan=lifespan)
register_error_handlers(app)  # one JSON error shape
app.include_router(vehicle.router)  # Router
