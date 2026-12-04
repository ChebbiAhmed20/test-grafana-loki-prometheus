"""Shared pytest fixtures for Smart Factory unit and API tests."""

from collections.abc import Generator
import os

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_factory.db")
os.environ.setdefault("SIMULATION_ENABLED", "false")

from fastapi.testclient import TestClient
import pytest
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.main import app
from app.services import seed_machines
from app.simulation import sim_state


@pytest.fixture(autouse=True)
def reset_database_and_sim() -> Generator[None, None, None]:
    """Recreate tables and reset simulation state before each test."""
    sim_state.set_mode("normal")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_machines(db, 10)
    yield
    sim_state.set_mode("normal")
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy session for unit tests."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    """Yield a FastAPI TestClient."""
    with TestClient(app) as test_client:
        yield test_client
