"""SQLAlchemy domain models for production machines, jobs, and factory events."""

from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utcnow() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class MachineStatus(str, Enum):
    """Possible states of a virtual factory machine or robot."""

    IDLE = "IDLE"
    RUNNING = "RUNNING"
    OFFLINE = "OFFLINE"
    FAILED = "FAILED"


class JobStatus(str, Enum):
    """Possible lifecycle states of a manufacturing production job."""

    QUEUED = "QUEUED"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    DEFECTIVE = "DEFECTIVE"
    CANCELLED = "CANCELLED"


class Machine(Base):
    """Virtual factory machine/robot tracked in PostgreSQL."""

    __tablename__ = "machines"

    machine_id: Mapped[str] = mapped_column(String(16), primary_key=True, index=True)
    line_name: Mapped[str] = mapped_column(String(24), default="LINE-A", index=True)
    status: Mapped[str] = mapped_column(String(24), default=MachineStatus.IDLE.value, index=True)
    current_job: Mapped[str | None] = mapped_column(String(36), nullable=True)
    temperature_c: Mapped[float] = mapped_column(Float, default=42.0)
    jobs_completed: Mapped[int] = mapped_column(Integer, default=0)
    last_activity: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ProductionJob(Base):
    """Simulated manufacturing production job."""

    __tablename__ = "production_jobs"

    job_id: Mapped[str] = mapped_column(String(36), primary_key=True, index=True)
    product_code: Mapped[str] = mapped_column(String(36), index=True)
    machine_id: Mapped[str | None] = mapped_column(
        String(16), ForeignKey("machines.machine_id"), nullable=True, index=True
    )
    status: Mapped[str] = mapped_column(String(24), default=JobStatus.QUEUED.value, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ProductionEvent(Base):
    """Audit event recorded during production job processing."""

    __tablename__ = "production_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    job_id: Mapped[str] = mapped_column(String(36), index=True)
    machine_id: Mapped[str | None] = mapped_column(String(16), nullable=True)
    event_type: Mapped[str] = mapped_column(String(48), index=True)
    status: Mapped[str] = mapped_column(String(24))
    message: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
