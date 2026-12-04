"""Background simulation engine generating factory production activity and incidents."""

import asyncio
import logging
import random

from app.database import SimulatedDatabaseError, db_session_scope
from app.logging import log_event
from app.metrics import simulation_errors_total, simulation_events_total
from app.models import JobStatus, ProductionJob
from app.services.factory_service import complete_production_run, create_job
from app.simulation.state import sim_state


async def run_simulation_tick() -> None:
    """Execute one simulation cycle: create jobs, complete production runs, emit events."""
    profile = sim_state.profile
    simulation_events_total.labels(mode=profile.mode, event_type="tick").inc()

    if profile.mode == "high_load":
        log_event(
            logging.WARNING,
            "high_load_detected",
            "High load mode active: processing elevated production job volume",
            mode=profile.mode,
        )
    elif profile.mode == "high_latency":
        delay_ms = random.uniform(profile.min_latency_ms, profile.max_latency_ms)
        log_event(
            logging.WARNING,
            "high_latency",
            f"High latency detected: {delay_ms:.0f}ms simulated delay",
            mode=profile.mode,
            latency_ms=round(delay_ms, 1),
        )

    try:
        with db_session_scope() as db:
            pending_jobs = (
                db.query(ProductionJob)
                .filter(ProductionJob.status == JobStatus.ASSIGNED.value)
                .limit(profile.jobs_per_tick)
                .all()
            )
            for job in pending_jobs:
                should_fail = random.random() < profile.error_rate
                complete_production_run(db, job.job_id, passed=not should_fail)
                simulation_events_total.labels(
                    mode=profile.mode,
                    event_type="run_defective" if should_fail else "run_completed",
                ).inc()
                if should_fail:
                    simulation_errors_total.labels(
                        mode=profile.mode, error_type="defect_failure"
                    ).inc()

            for _ in range(profile.jobs_per_tick):
                product_code = f"PROD-{random.randint(1000, 9999)}"
                create_job(db, product_code=product_code, assign_machine=True)
                simulation_events_total.labels(
                    mode=profile.mode, event_type="job_created"
                ).inc()
    except SimulatedDatabaseError:
        pass
    except Exception as exc:
        simulation_errors_total.labels(mode=profile.mode, error_type=type(exc).__name__).inc()
        log_event(
            logging.ERROR,
            "simulation_tick_error",
            f"Unexpected simulation error: {exc}",
            mode=profile.mode,
            error=str(exc),
        )


async def simulation_loop(stop_event: asyncio.Event) -> None:
    """Continuously run simulation ticks until stop_event is set."""
    log_event(
        logging.INFO,
        "simulation_started",
        f"Factory simulation engine started in {sim_state.mode} mode",
        mode=sim_state.mode,
    )
    while not stop_event.is_set():
        if sim_state.enabled:
            await run_simulation_tick()
        interval = sim_state.profile.tick_interval_seconds
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=interval)
        except asyncio.TimeoutError:
            continue
    log_event(
        logging.INFO,
        "simulation_stopped",
        "Factory simulation engine stopped",
        mode=sim_state.mode,
    )
