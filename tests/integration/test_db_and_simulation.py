"""Integration tests for Smart Factory simulation ticks and database persistence."""

import asyncio
import os

import pytest
from sqlalchemy import create_engine, text

from app.database import SessionLocal
from app.models import ProductionJob
from app.simulation import sim_state
from app.simulation.engine import run_simulation_tick


def test_simulation_tick_persists_jobs(db_session) -> None:
    sim_state.set_mode("normal")
    asyncio.run(run_simulation_tick())
    jobs = db_session.query(ProductionJob).all()
    assert len(jobs) >= 1


@pytest.mark.skipif(
    not os.getenv("INTEGRATION_DB_URL"),
    reason="INTEGRATION_DB_URL not set; skipping live PostgreSQL integration check",
)
def test_live_postgres_connectivity() -> None:
    db_url = os.environ["INTEGRATION_DB_URL"]
    if db_url.startswith("postgresql://"):
        db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)
    pg_engine = create_engine(db_url)
    with pg_engine.connect() as conn:
        result = conn.execute(text("SELECT 1")).scalar()
        assert result == 1
    assert SessionLocal is not None
