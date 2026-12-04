"""Prometheus metrics package."""

from app.metrics.prometheus import (
    active_machines,
    database_errors_total,
    database_operation_duration_seconds,
    database_operations_total,
    defect_failures_total,
    http_errors_total,
    http_request_duration_seconds,
    http_requests_in_progress,
    http_requests_total,
    jobs_total,
    offline_machines,
    production_runs_total,
    simulation_errors_total,
    simulation_events_total,
)

__all__ = [
    "http_requests_total",
    "http_request_duration_seconds",
    "http_requests_in_progress",
    "http_errors_total",
    "jobs_total",
    "production_runs_total",
    "defect_failures_total",
    "active_machines",
    "offline_machines",
    "database_operations_total",
    "database_errors_total",
    "database_operation_duration_seconds",
    "simulation_events_total",
    "simulation_errors_total",
]
