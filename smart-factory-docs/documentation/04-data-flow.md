# 4. Data Flow

## 1. Business Data Flow

```text
Simulation Engine / Client HTTP Request
        ↓
FastAPI Router (app/api/routes.py)
        ↓
Production Service (app/services/production_service.py)
        ↓
SQLAlchemy ORM -> PostgreSQL (machines, orders, production_events)
```

- On startup (`app/main.py` lifespan), `seed_machines()` ensures virtual machines `M001` through `M050` exist in PostgreSQL.
- Orders are created via `POST /orders` or the background `simulation_loop()`. Each order is assigned an `IDLE` machine (status becomes `RUNNING`), and an audit row is written to `production_events`.
- Completing a production run (`POST /productions` or simulation tick) marks the order `COMPLETED` or `FAILED` and updates the machine's `status`, `production_count`, and `health_level`.

## 2. Metrics Data Flow

```text
HTTP Middleware & Domain Services
        ↓
prometheus_client Registry (app/metrics/prometheus.py)
        ↓
GET /metrics (every 5s)
        ↓
Prometheus TSDB (http://prometheus:9090)
        ↓
Grafana Dashboards (PromQL)
```

## 3. Log Data Flow

```text
app/logging/structured.py (JSON to stdout)
        ↓
Docker Container Log Driver
        ↓
Promtail (docker_sd_configs, label logging=promtail)
        ↓
Loki (http://loki:3100/loki/api/v1/push)
        ↓
Grafana Explore / Log Panels (LogQL)
```

Promtail parses each JSON log line and extracts `level`, `service`, and `event` as Loki stream labels.

## 4. Incident Data Flow

When `POST /simulation/database-failure` is triggered:
1. `sim_state.profile.db_failure_active` becomes `True`.
2. `run_db_operation()` raises `SimulatedDatabaseError`, increments `database_errors_total` and `simulation_errors_total`, and logs `ERROR` (`event="database_timeout"`).
3. FastAPI returns HTTP `500`, incrementing `http_errors_total`.
4. Prometheus scrapes the spike; Promtail ships the `ERROR` logs to Loki.
5. Grafana displays the error-rate spike alongside the exact `database_timeout` log lines.
