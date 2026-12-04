"""REST API endpoints for Smart Factory health, machines, jobs, production, metrics, and simulation."""

import asyncio
import logging
import random

from fastapi import APIRouter, Depends, HTTPException, Response, status
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from sqlalchemy.orm import Session

from app.database import SimulatedDatabaseError, check_database_connection, get_db
from app.logging import log_event
from app.schemas import (
    HealthResponse,
    JobCreate,
    JobResponse,
    MachineResponse,
    ProductionRunCreate,
    ProductionRunResponse,
    SimulationStatusResponse,
)
from app.services import (
    complete_production_run,
    create_job,
    get_job,
    get_machine,
    list_jobs,
    list_machines,
    recover_all_machines,
    trigger_machine_failures,
)
from app.simulation import sim_state

router = APIRouter()


async def _apply_simulated_latency(endpoint: str) -> None:
    """Apply artificial latency according to the active simulation profile."""
    profile = sim_state.profile
    delay_ms = random.uniform(profile.min_latency_ms, profile.max_latency_ms)
    if delay_ms >= 500:
        log_event(
            logging.WARNING,
            "high_latency",
            f"Slow response ({delay_ms:.0f}ms) on {endpoint}",
            mode=profile.mode,
            latency_ms=round(delay_ms, 1),
        )
    await asyncio.sleep(delay_ms / 1000.0)


def _build_sim_status(message: str) -> SimulationStatusResponse:
    p = sim_state.profile
    avg_latency = (p.min_latency_ms + p.max_latency_ms) / 2.0
    return SimulationStatusResponse(
        mode=p.mode,
        enabled=sim_state.enabled,
        tick_interval_seconds=p.tick_interval_seconds,
        error_rate=p.error_rate,
        base_latency_ms=avg_latency,
        db_failure_active=p.db_failure_active,
        machine_failure_active=p.machine_failure_active,
        message=message,
    )


@router.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    """Check API and database connectivity."""
    db_ok, _ = check_database_connection()
    if sim_state.profile.db_failure_active:
        db_status = "simulated_failure"
    elif db_ok:
        db_status = "connected"
    else:
        db_status = "disconnected"
    return HealthResponse(
        status="healthy",
        database=db_status,
        simulation_mode=sim_state.mode,
    )


@router.get("/metrics", tags=["Observability"])
def metrics() -> Response:
    """Expose Prometheus metrics in text exposition format."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@router.get("/machines", response_model=list[MachineResponse], tags=["Machines"])
async def get_machines(
    status_filter: str | None = None, db: Session = Depends(get_db)
) -> list[MachineResponse]:
    """List all virtual factory machines."""
    await _apply_simulated_latency("/machines")
    try:
        return list_machines(db, status=status_filter)
    except SimulatedDatabaseError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)
        ) from exc


@router.get("/machines/{machine_id}", response_model=MachineResponse, tags=["Machines"])
async def get_machine_by_id(machine_id: str, db: Session = Depends(get_db)) -> MachineResponse:
    """Retrieve details for a specific virtual factory machine."""
    await _apply_simulated_latency("/machines/{machine_id}")
    try:
        machine = get_machine(db, machine_id)
    except SimulatedDatabaseError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)
        ) from exc
    if machine is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Machine not found")
    return machine


@router.get("/jobs", response_model=list[JobResponse], tags=["Production Jobs"])
async def get_jobs(limit: int = 100, db: Session = Depends(get_db)) -> list[JobResponse]:
    """List recent production jobs."""
    await _apply_simulated_latency("/jobs")
    try:
        return list_jobs(db, limit=limit)
    except SimulatedDatabaseError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)
        ) from exc


@router.get("/jobs/{job_id}", response_model=JobResponse, tags=["Production Jobs"])
async def get_job_by_id(job_id: str, db: Session = Depends(get_db)) -> JobResponse:
    """Retrieve a specific production job by ID."""
    await _apply_simulated_latency("/jobs/{job_id}")
    try:
        job = get_job(db, job_id)
    except SimulatedDatabaseError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)
        ) from exc
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return job


@router.post(
    "/jobs",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Production Jobs"],
)
async def create_new_job(payload: JobCreate, db: Session = Depends(get_db)) -> JobResponse:
    """Create a new production job and assign an idle machine."""
    await _apply_simulated_latency("/jobs")
    try:
        return create_job(db, product_code=payload.product_code, assign_machine=True)
    except SimulatedDatabaseError as exc:
        log_event(
            logging.ERROR,
            "job_processing_failed",
            f"Job processing failed: {exc}",
            product_code=payload.product_code,
            error=str(exc),
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)
        ) from exc


@router.post("/production", response_model=ProductionRunResponse, tags=["Production Runs"])
async def process_production_run(
    payload: ProductionRunCreate, db: Session = Depends(get_db)
) -> ProductionRunResponse:
    """Complete or mark defective a production run for an existing job."""
    await _apply_simulated_latency("/production")
    try:
        job = complete_production_run(db, job_id=payload.job_id, passed=payload.passed)
    except SimulatedDatabaseError as exc:
        log_event(
            logging.ERROR,
            "production_run_failed",
            f"Production run processing failed: {exc}",
            job_id=payload.job_id,
            error=str(exc),
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)
        ) from exc
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return ProductionRunResponse(
        job_id=job.job_id,
        machine_id=job.machine_id,
        status=job.status,
        message=f"Job {job.job_id} marked {job.status}",
    )


@router.get("/simulation/status", response_model=SimulationStatusResponse, tags=["Simulation"])
def simulation_status() -> SimulationStatusResponse:
    """Return the current simulation engine configuration and mode."""
    return _build_sim_status(sim_state.profile.description)


@router.post("/simulation/normal", response_model=SimulationStatusResponse, tags=["Simulation"])
def set_simulation_normal(db: Session = Depends(get_db)) -> SimulationStatusResponse:
    """Switch simulation engine to normal mode and recover machines."""
    sim_state.set_mode("normal")
    recovered = recover_all_machines(db)
    log_event(
        logging.INFO,
        "simulation_mode_changed",
        f"Simulation switched to normal mode (recovered {recovered} machines)",
        mode="normal",
    )
    return _build_sim_status(f"Normal mode active (recovered {recovered} machines)")


@router.post(
    "/simulation/high-load", response_model=SimulationStatusResponse, tags=["Simulation"]
)
def set_simulation_high_load() -> SimulationStatusResponse:
    """Switch simulation engine to high-load burst mode."""
    sim_state.set_mode("high_load")
    log_event(
        logging.WARNING,
        "simulation_mode_changed",
        "Simulation switched to high_load mode",
        mode="high_load",
    )
    return _build_sim_status("High-load mode activated")


@router.post(
    "/simulation/database-failure",
    response_model=SimulationStatusResponse,
    tags=["Simulation"],
)
def set_simulation_database_failure() -> SimulationStatusResponse:
    """Simulate database connection timeouts and query failures."""
    sim_state.set_mode("database_failure")
    log_event(
        logging.ERROR,
        "simulation_mode_changed",
        "Simulation switched to database_failure mode",
        mode="database_failure",
    )
    return _build_sim_status("Database failure simulation activated")


@router.post(
    "/simulation/machine-failure",
    response_model=SimulationStatusResponse,
    tags=["Simulation"],
)
def set_simulation_machine_failure(db: Session = Depends(get_db)) -> SimulationStatusResponse:
    """Simulate multiple factory machines failing or going offline."""
    sim_state.set_mode("machine_failure")
    affected = trigger_machine_failures(db, fail_count=15)
    log_event(
        logging.ERROR,
        "simulation_mode_changed",
        f"Simulation switched to machine_failure mode ({affected} machines affected)",
        mode="machine_failure",
    )
    return _build_sim_status(f"Machine failure simulation activated ({affected} machines affected)")


@router.post(
    "/simulation/high-latency",
    response_model=SimulationStatusResponse,
    tags=["Simulation"],
)
def set_simulation_high_latency() -> SimulationStatusResponse:
    """Simulate high API latency (500-2000ms)."""
    sim_state.set_mode("high_latency")
    log_event(
        logging.WARNING,
        "simulation_mode_changed",
        "Simulation switched to high_latency mode",
        mode="high_latency",
    )
    return _build_sim_status("High-latency simulation activated")


@router.post("/simulation/reset", response_model=SimulationStatusResponse, tags=["Simulation"])
def reset_simulation(db: Session = Depends(get_db)) -> SimulationStatusResponse:
    """Reset simulation back to normal mode and recover all machines."""
    sim_state.set_mode("normal")
    recovered = recover_all_machines(db)
    log_event(
        logging.INFO,
        "simulation_reset",
        f"Simulation reset to normal mode (recovered {recovered} machines)",
        mode="normal",
    )
    return _build_sim_status(f"Simulation reset to normal (recovered {recovered} machines)")
