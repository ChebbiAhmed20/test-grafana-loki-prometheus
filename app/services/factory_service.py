"""Domain services for factory machines, production jobs, and runs with metrics and logging."""

import logging
import random
import time
import uuid
from collections.abc import Callable
from datetime import datetime, timezone
from typing import TypeVar

from sqlalchemy.orm import Session

from app.database import SimulatedDatabaseError
from app.logging import log_event
from app.metrics import (
    active_machines,
    database_errors_total,
    database_operation_duration_seconds,
    database_operations_total,
    defect_failures_total,
    jobs_total,
    offline_machines,
    production_runs_total,
    simulation_errors_total,
)
from app.models import JobStatus, Machine, MachineStatus, ProductionEvent, ProductionJob
from app.simulation.state import sim_state

T = TypeVar("T")
PRODUCTION_LINES = ("LINE-A", "LINE-B", "LINE-C", "LINE-D", "LINE-E")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def run_db_operation(operation: str, fn: Callable[[], T]) -> T:
    """Execute a database operation with latency tracking and failure injection."""
    start = time.perf_counter()
    profile = sim_state.profile

    if profile.db_failure_active:
        elapsed = time.perf_counter() - start
        database_operation_duration_seconds.labels(operation=operation).observe(elapsed)
        database_operations_total.labels(operation=operation, status="error").inc()
        database_errors_total.labels(operation=operation, error_type="connection_timeout").inc()
        simulation_errors_total.labels(mode=profile.mode, error_type="database_timeout").inc()
        log_event(
            logging.ERROR,
            "database_timeout",
            f"Database connection timeout during {operation}",
            mode=profile.mode,
            error="SimulatedDatabaseError",
        )
        raise SimulatedDatabaseError(f"Simulated database connection timeout during {operation}")

    try:
        result = fn()
        elapsed = time.perf_counter() - start
        database_operation_duration_seconds.labels(operation=operation).observe(elapsed)
        database_operations_total.labels(operation=operation, status="success").inc()
        return result
    except Exception as exc:
        elapsed = time.perf_counter() - start
        database_operation_duration_seconds.labels(operation=operation).observe(elapsed)
        database_operations_total.labels(operation=operation, status="error").inc()
        database_errors_total.labels(operation=operation, error_type=type(exc).__name__).inc()
        log_event(
            logging.ERROR,
            "database_query_failed",
            f"Database operation {operation} failed: {exc}",
            mode=profile.mode,
            error=str(exc),
        )
        raise


def seed_machines(db: Session, count: int) -> int:
    """Ensure virtual machines M001..M{count:03d} exist in the database."""
    existing_ids = {row[0] for row in db.query(Machine.machine_id).all()}
    created = 0
    for idx in range(1, count + 1):
        mid = f"M{idx:03d}"
        if mid not in existing_ids:
            db.add(
                Machine(
                    machine_id=mid,
                    line_name=PRODUCTION_LINES[(idx - 1) % len(PRODUCTION_LINES)],
                    status=MachineStatus.IDLE.value,
                    temperature_c=round(random.uniform(36.0, 48.0), 1),
                    jobs_completed=0,
                    last_activity=_utc_now(),
                )
            )
            created += 1
    if created:
        db.commit()
    refresh_machine_gauges(db)
    return created


def refresh_machine_gauges(db: Session) -> tuple[int, int]:
    """Update Prometheus gauges for active and offline/failed machines."""
    machines = db.query(Machine).all()
    active = sum(
        1
        for m in machines
        if m.status in (MachineStatus.IDLE.value, MachineStatus.RUNNING.value)
    )
    offline = sum(
        1
        for m in machines
        if m.status in (MachineStatus.OFFLINE.value, MachineStatus.FAILED.value)
    )
    active_machines.set(active)
    offline_machines.set(offline)
    return active, offline


def list_machines(db: Session, status: str | None = None) -> list[Machine]:
    """Return all virtual factory machines, optionally filtered by status."""

    def _query() -> list[Machine]:
        q = db.query(Machine).order_by(Machine.machine_id.asc())
        if status:
            q = q.filter(Machine.status == status)
        return q.all()

    return run_db_operation("list_machines", _query)


def get_machine(db: Session, machine_id: str) -> Machine | None:
    """Return a single machine by ID."""
    return run_db_operation(
        "get_machine",
        lambda: db.query(Machine).filter(Machine.machine_id == machine_id).first(),
    )


def list_jobs(db: Session, limit: int = 100) -> list[ProductionJob]:
    """Return recent production jobs."""
    return run_db_operation(
        "list_jobs",
        lambda: db.query(ProductionJob).order_by(ProductionJob.created_at.desc()).limit(limit).all(),
    )


def get_job(db: Session, job_id: str) -> ProductionJob | None:
    """Return a single production job by ID."""
    return run_db_operation(
        "get_job",
        lambda: db.query(ProductionJob).filter(ProductionJob.job_id == job_id).first(),
    )


def create_job(db: Session, product_code: str, assign_machine: bool = True) -> ProductionJob:
    """Create a new production job and optionally assign an idle machine."""

    def _op() -> ProductionJob:
        job_id = f"JOB-{uuid.uuid4().hex[:8].upper()}"
        machine: Machine | None = None
        status = JobStatus.QUEUED.value

        if assign_machine:
            machine = (
                db.query(Machine)
                .filter(Machine.status == MachineStatus.IDLE.value)
                .order_by(Machine.jobs_completed.asc())
                .first()
            )
            if machine is not None:
                machine.status = MachineStatus.RUNNING.value
                machine.current_job = job_id
                machine.temperature_c = round(min(92.0, machine.temperature_c + 4.5), 1)
                machine.last_activity = _utc_now()
                status = JobStatus.ASSIGNED.value

        job = ProductionJob(
            job_id=job_id,
            product_code=product_code,
            machine_id=machine.machine_id if machine else None,
            status=status,
            created_at=_utc_now(),
        )
        db.add(job)
        db.add(
            ProductionEvent(
                job_id=job_id,
                machine_id=job.machine_id,
                event_type="job_created",
                status=status,
                message=f"Job {job_id} created for {product_code}",
            )
        )
        db.commit()
        db.refresh(job)

        jobs_total.labels(status=status).inc()
        refresh_machine_gauges(db)

        log_event(
            logging.INFO,
            "job_created",
            f"Production job {job_id} created with status {status}",
            job_id=job_id,
            product_code=product_code,
            machine_id=job.machine_id,
            status=status,
        )
        if machine is not None:
            log_event(
                logging.INFO,
                "machine_started",
                f"Machine {machine.machine_id} started production for {job_id}",
                job_id=job_id,
                machine_id=machine.machine_id,
            )
        else:
            log_event(
                logging.WARNING,
                "machine_unavailable",
                f"No idle machine available for job {job_id}",
                job_id=job_id,
            )
        return job

    return run_db_operation("create_job", _op)


def complete_production_run(
    db: Session, job_id: str, passed: bool = True
) -> ProductionJob | None:
    """Complete or mark defective a production run for an existing job."""

    def _op() -> ProductionJob | None:
        job = db.query(ProductionJob).filter(ProductionJob.job_id == job_id).first()
        if job is None:
            return None

        machine: Machine | None = None
        if job.machine_id:
            machine = db.query(Machine).filter(Machine.machine_id == job.machine_id).first()

        if passed:
            job.status = JobStatus.COMPLETED.value
            job.completed_at = _utc_now()
            production_runs_total.labels(status="completed").inc()
            jobs_total.labels(status=JobStatus.COMPLETED.value).inc()
            if machine is not None:
                machine.status = MachineStatus.IDLE.value
                machine.current_job = None
                machine.jobs_completed += 1
                machine.temperature_c = max(36.0, round(machine.temperature_c - 2.0, 1))
                machine.last_activity = _utc_now()
            log_event(
                logging.INFO,
                "production_completed",
                f"Job {job.job_id} completed successfully",
                job_id=job.job_id,
                machine_id=job.machine_id,
                status=job.status,
            )
        else:
            job.status = JobStatus.DEFECTIVE.value
            job.completed_at = _utc_now()
            production_runs_total.labels(status="defective").inc()
            defect_failures_total.inc()
            jobs_total.labels(status=JobStatus.DEFECTIVE.value).inc()
            if machine is not None:
                machine.status = MachineStatus.FAILED.value
                machine.current_job = None
                machine.temperature_c = 95.0
                machine.last_activity = _utc_now()
            log_event(
                logging.ERROR,
                "defect_detected",
                f"Production defect detected for job {job.job_id}",
                job_id=job.job_id,
                machine_id=job.machine_id,
                status=job.status,
            )

        db.add(
            ProductionEvent(
                job_id=job.job_id,
                machine_id=job.machine_id,
                event_type="production_completed" if passed else "defect_detected",
                status=job.status,
                message=f"Job {job.job_id} marked {job.status}",
            )
        )
        db.commit()
        db.refresh(job)
        refresh_machine_gauges(db)
        return job

    return run_db_operation("complete_production_run", _op)


def trigger_machine_failures(db: Session, fail_count: int = 15) -> int:
    """Mark up to `fail_count` machines as FAILED/OFFLINE to simulate a line outage."""
    machines = (
        db.query(Machine)
        .filter(Machine.status.in_([MachineStatus.IDLE.value, MachineStatus.RUNNING.value]))
        .limit(fail_count)
        .all()
    )
    affected = 0
    for idx, machine in enumerate(machines):
        machine.status = MachineStatus.FAILED.value if idx % 2 == 0 else MachineStatus.OFFLINE.value
        machine.current_job = None
        machine.temperature_c = 98.0 if machine.status == MachineStatus.FAILED.value else 25.0
        machine.last_activity = _utc_now()
        affected += 1
        log_event(
            logging.WARNING,
            "machine_unavailable",
            f"Machine {machine.machine_id} ({machine.line_name}) entered {machine.status} state",
            machine_id=machine.machine_id,
            status=machine.status,
            mode=sim_state.mode,
        )
    if affected:
        db.commit()
    refresh_machine_gauges(db)
    return affected


def recover_all_machines(db: Session) -> int:
    """Restore all OFFLINE/FAILED machines back to IDLE."""
    machines = (
        db.query(Machine)
        .filter(Machine.status.in_([MachineStatus.OFFLINE.value, MachineStatus.FAILED.value]))
        .all()
    )
    recovered = 0
    for machine in machines:
        machine.status = MachineStatus.IDLE.value
        machine.current_job = None
        machine.temperature_c = 42.0
        machine.last_activity = _utc_now()
        recovered += 1
    if recovered:
        db.commit()
    refresh_machine_gauges(db)
    return recovered
