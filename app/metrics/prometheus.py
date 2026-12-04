"""Prometheus metrics definitions for the Smart Factory Platform."""

from prometheus_client import Counter, Gauge, Histogram

# HTTP Metrics
http_requests_total = Counter(
    "http_requests_total",
    "Total number of HTTP requests handled by the API",
    ["method", "endpoint", "status"],
)

http_request_duration_seconds = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
    buckets=(0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)

http_requests_in_progress = Gauge(
    "http_requests_in_progress",
    "Number of HTTP requests currently in progress",
    ["method", "endpoint"],
)

http_errors_total = Counter(
    "http_errors_total",
    "Total number of HTTP error responses (4xx and 5xx)",
    ["method", "endpoint", "status"],
)

# Factory Business Simulation Metrics
jobs_total = Counter(
    "jobs_total",
    "Total number of simulated production jobs by status",
    ["status"],
)

production_runs_total = Counter(
    "production_runs_total",
    "Total number of production runs processed by status",
    ["status"],
)

defect_failures_total = Counter(
    "defect_failures_total",
    "Total number of defective production runs",
)

active_machines = Gauge(
    "active_machines",
    "Current number of operational machines (IDLE or RUNNING)",
)

offline_machines = Gauge(
    "offline_machines",
    "Current number of unavailable machines (OFFLINE or FAILED)",
)

# Database Metrics
database_operations_total = Counter(
    "database_operations_total",
    "Total number of database operations",
    ["operation", "status"],
)

database_errors_total = Counter(
    "database_errors_total",
    "Total number of database errors",
    ["operation", "error_type"],
)

database_operation_duration_seconds = Histogram(
    "database_operation_duration_seconds",
    "Database operation latency in seconds",
    ["operation"],
    buckets=(0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5),
)

# Simulation Metrics
simulation_events_total = Counter(
    "simulation_events_total",
    "Total number of simulation events generated",
    ["mode", "event_type"],
)

simulation_errors_total = Counter(
    "simulation_errors_total",
    "Total number of simulated errors",
    ["mode", "error_type"],
)
