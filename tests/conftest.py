"""Component test fixtures: a fresh in-memory SQLite database per test."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import database, main


@pytest.fixture
def client(monkeypatch):
    """TestClient on an empty in-memory database (real lifespan and get_db run against it)"""
    # StaticPool: one shared connection, so every thread sees the same in-memory database
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    monkeypatch.setattr(main, "engine", engine)  # lifespan creates tables here
    monkeypatch.setattr(
        database,
        "SessionLocal",
        sessionmaker(bind=engine, autoflush=False, expire_on_commit=False),
    )
    with TestClient(main.app) as c:  # `with` runs the lifespan
        yield c
    engine.dispose()
