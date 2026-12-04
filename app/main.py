"""FastAPI application entry point with lifespan and Prometheus HTTP middleware."""

import asyncio
import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response

from app.api import router
from app.config import settings
from app.database import Base, db_session_scope, engine
from app.logging import configure_logging, log_event
from app.metrics import (
    http_errors_total,
    http_request_duration_seconds,
    http_requests_in_progress,
    http_requests_total,
)
from app.services import seed_machines
from app.simulation import sim_state
from app.simulation.engine import simulation_loop

configure_logging()


def _normalize_endpoint(request: Request) -> str:
    """Return route template path when available to prevent high-cardinality metric labels."""
    route = request.scope.get("route")
    if route is not None and hasattr(route, "path"):
        return str(route.path)
    return request.url.path


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database schema, seed machines, and manage simulation loop."""
    Base.metadata.create_all(bind=engine)
    with db_session_scope() as db:
        seeded = seed_machines(db, settings.initial_machine_count)

    sim_state.enabled = settings.simulation_enabled
    sim_state.set_mode(settings.simulation_mode)

    log_event(
        logging.INFO,
        "application_started",
        f"{settings.app_name} v{settings.app_version} started",
        mode=sim_state.mode,
    )
    if seeded:
        log_event(
            logging.INFO,
            "machines_seeded",
            f"Seeded {seeded} virtual factory machines",
        )

    stop_event = asyncio.Event()
    sim_task: asyncio.Task[None] | None = None
    if sim_state.enabled:
        sim_task = asyncio.create_task(simulation_loop(stop_event))

    try:
        yield
    finally:
        stop_event.set()
        if sim_task is not None:
            await sim_task
        log_event(logging.INFO, "application_stopped", "Application shutdown complete")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Simulated Smart Factory Platform for DevOps & Observability",
    lifespan=lifespan,
)


@app.middleware("http")
async def prometheus_http_middleware(request: Request, call_next) -> Response:
    """Record HTTP request count, latency, in-progress gauge, and errors."""
    method = request.method
    raw_path = request.url.path
    http_requests_in_progress.labels(method=method, endpoint=raw_path).inc()
    start = time.perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        elapsed = time.perf_counter() - start
        endpoint = _normalize_endpoint(request)
        http_requests_in_progress.labels(method=method, endpoint=raw_path).dec()
        http_requests_total.labels(
            method=method, endpoint=endpoint, status=str(status_code)
        ).inc()
        http_request_duration_seconds.labels(method=method, endpoint=endpoint).observe(elapsed)
        if status_code >= 400:
            http_errors_total.labels(
                method=method, endpoint=endpoint, status=str(status_code)
            ).inc()


app.include_router(router)
