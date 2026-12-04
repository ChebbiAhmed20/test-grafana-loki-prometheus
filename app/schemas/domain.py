"""Pydantic schemas for Smart Factory API requests and responses."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    """Response returned by GET /health."""

    status: str
    database: str
    simulation_mode: str


class MachineResponse(BaseModel):
    """Serialized representation of a virtual factory machine."""

    model_config = ConfigDict(from_attributes=True)

    machine_id: str
    line_name: str
    status: str
    current_job: str | None = None
    temperature_c: float
    jobs_completed: int
    last_activity: datetime


class JobCreate(BaseModel):
    """Payload to create a new production job."""

    product_code: str = Field(..., min_length=1, max_length=36, examples=["PROD-1001"])


class JobResponse(BaseModel):
    """Serialized representation of a production job."""

    model_config = ConfigDict(from_attributes=True)

    job_id: str
    product_code: str
    machine_id: str | None = None
    status: str
    created_at: datetime
    completed_at: datetime | None = None


class ProductionRunCreate(BaseModel):
    """Payload to complete or fail a production run for a job."""

    job_id: str = Field(..., min_length=1, max_length=36)
    passed: bool = True


class ProductionRunResponse(BaseModel):
    """Result of a production run execution."""

    job_id: str
    machine_id: str | None = None
    status: str
    message: str


class SimulationStatusResponse(BaseModel):
    """Current state of the simulation engine."""

    mode: str
    enabled: bool
    tick_interval_seconds: float
    error_rate: float
    base_latency_ms: float
    db_failure_active: bool
    machine_failure_active: bool
    message: str
