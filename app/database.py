import warnings
from collections.abc import Iterator

from sqlalchemy import create_engine, exc
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings


# --- Engine ---
connect_args = {}
if settings.database_url.startswith("sqlite"):
    # Allow multithreaded access from one request
    connect_args["check_same_thread"] = False
    # Ignore SQLite's no Decimal type error
    warnings.filterwarnings(
        "ignore",
        message=r".*does \*not\* support Decimal objects natively.*",
        category=exc.SAWarning,
    )
engine = create_engine(settings.database_url, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


# --- ORM base ---
class Base(DeclarativeBase):
    pass


# --- Session ---
def get_db() -> Iterator[Session]:
    """One local database session per request"""
    db = SessionLocal()  # create new session
    try:
        yield db  # hand session to FastAPI
    finally:
        db.close()  # ensure session is closed regardless of results
