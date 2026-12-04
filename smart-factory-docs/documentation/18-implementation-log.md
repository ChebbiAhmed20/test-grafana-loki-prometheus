# 18. Implementation Log

This document records the actual implementation steps, issues encountered, fixes applied, and verifications performed while building the **Smart Factory Platform — DevOps & Observability** project.

> **Status of the factory conversion:** Steps 1–6 were carried out and verified on the previous version of the project (a different business subject, same stack). Their names are updated here to the factory domain. The results must be re-verified once the code is renamed (see Step 7).

## Step 1 — Project Scaffolding & FastAPI Domain
- **Implemented:** Created `.env.example`, `.gitignore`, `requirements.txt`, `pyproject.toml`, and `app/` (`config.py`, `database.py`, `models/domain.py`, `schemas/domain.py`, `services/production_service.py`, `simulation/state.py`, `simulation/engine.py`, `api/routes.py`, `main.py`).
- **Verification:** `Base.metadata.create_all` and `seed_machines()` initialized `M001`–`M050` in PostgreSQL on startup.

## Step 2 — Prometheus Metrics & Structured JSON Logging
- **Implemented:** Added `app/metrics/prometheus.py` (HTTP, business, database, and simulation metrics) and `app/logging/structured.py` (`StructuredJsonFormatter` outputting JSON with `timestamp`, `level`, `service`, `event`, and domain context fields to `stdout`).
- **Verification:** `GET /metrics` returned Prometheus exposition text; container `stdout` emitted single-line JSON logs.

## Step 3 — Docker, Docker Compose & Monitoring Stack
- **Implemented:** Created `docker/Dockerfile` (`python:3.12-slim`, non-root `appuser`, `/health` `HEALTHCHECK`) and `compose.yml` (`database`, `api`, `prometheus`, `loki`, `log-collector`, `grafana` on `devops-network`).
- **Issue & Fix 1 (Host Port 5432):** Host port `5432` was already bound by another PostgreSQL instance (`virela-postgres`). Mapped `database` to host port `5433` (`POSTGRES_HOST_PORT:-5433`) while keeping `5432` internally on `devops-network`.
- **Issue & Fix 2 (SQLAlchemy Driver):** SQLAlchemy 2.1.9 defaulted `postgresql://` to `psycopg` (v3), causing `ModuleNotFoundError: No module named 'psycopg'` in the container. Updated `_build_engine()` in `app/database.py` to rewrite `postgresql://` to `postgresql+psycopg2://`.
- **Verification:** `docker compose config -q` passed; `docker compose up -d --build` started all 6 containers, with `factory-postgres` and `factory-api` reporting `healthy`.

## Step 4 — Automated Testing & Linting
- **Implemented:** Added `tests/conftest.py`, `tests/unit/test_production_service.py`, `tests/api/test_endpoints.py`, and `tests/integration/test_db_and_simulation.py`.
- **Issue & Fix 3 (Circular Import):** `app/services/production_service.py` imported `app.simulation.state`, which triggered `app/simulation/__init__.py` importing `engine.py` back to `production_service.py`. Removed `engine` re-export from `app/simulation/__init__.py` and imported `simulation_loop` directly from `app.simulation.engine`.
- **Issue & Fix 4 (Import Sorting):** Fixed 4 `I001` import-order warnings flagged by `ruff`.
- **Verification:** All 13 tests in `pytest` (including `test_live_postgres_connectivity` against `localhost:5433`) passed; `ruff check --select E,F,I,W --ignore E501 app` passed with 0 errors.

## Step 5 — Live Observability & Incident Verification
- **Prometheus:** `http://localhost:9090/api/v1/targets` confirmed `factory-api` and `prometheus` targets are `up`.
- **Grafana:** `http://localhost:3000/api/health` returned `database: ok`; both `Prometheus` and `Loki` datasources are provisioned along with `Smart Factory Platform - Observability` and `Smart Factory Platform - Logs & Incidents` dashboards.
- **Loki & Promtail:** `http://localhost:3100/ready` returned `ready`; `http://localhost:3100/loki/api/v1/labels` confirmed `service`, `level`, `event`, `container`, and `compose_service` labels; `{service="factory-api"}` returned live log streams.
- **Incident Simulation:** Verified `POST /simulation/high-traffic`, `POST /simulation/machine-failure` (15 machines affected), `POST /simulation/high-latency`, `POST /simulation/database-failure` (`POST /orders` returned HTTP `500` with `Simulated database connection timeout`), and `POST /simulation/reset` (recovered 18 machines, `POST /orders` returned HTTP `201`).

## Step 6 — CI/CD & Documentation
- **Implemented:** Created `.github/workflows/ci.yml`, `README.md`, and the complete `documentation/` suite (`README.md` + `01` through `18`).
- **Verification:** `git init` initialized on branch `main`.

## Step 7 — Change of Subject to Factory (Pending)
- **Done:** Documentation converted to the factory domain. The technology stack is unchanged.
- **To do:** Rename the code, tests, and configuration to match this table.

| Previous name | Factory name |
|---|---|
| Delivery vehicle, `V001`–`V050` | Machine, `M001`–`M050` |
| Vehicle states `AVAILABLE`, `DELIVERING` | Machine states `IDLE`, `RUNNING` (`OFFLINE`, `FAILED` unchanged) |
| Order states `IN_TRANSIT`, `DELIVERED` | `IN_PRODUCTION`, `COMPLETED` |
| `customer_id` (`CUST-1001`) | `product_id` (`PROD-1001`) |
| `vehicle_id`, `battery_level`, `delivery_count` | `machine_id`, `health_level`, `production_count` |
| `/vehicles`, `/deliveries` | `/machines`, `/productions` |
| `/simulation/vehicle-failure` (mode `vehicle_failure`) | `/simulation/machine-failure` (mode `machine_failure`) |
| `deliveries_total{status="delivered"}` | `productions_total{status="completed"}` |
| `delivery_failures_total` | `production_failures_total` |
| `active_vehicles`, `offline_vehicles` | `active_machines`, `offline_machines` |
| `vehicle_unavailable`, `delivery_failed` | `machine_unavailable`, `production_failed` |
| `HighOfflineVehicles` | `HighOfflineMachines` |
| `delivery_events` table, `DeliveryEvent`, `DeliveryResponse` | `production_events`, `ProductionEvent`, `ProductionResponse` |
| `delivery_service.py`, `test_delivery_service.py` | `production_service.py`, `test_production_service.py` |
| `seed_vehicles()`, `assign_vehicle()`, `complete_delivery()` | `seed_machines()`, `assign_machine()`, `complete_production()` |
| `delivery-*` service and container names | `factory-*` |
| `delivery_user`, `delivery_pass`, `delivery_db` | `factory_user`, `factory_pass`, `factory_db` |
| `smart-delivery-observability.json`, `smart-delivery-api` image | `smart-factory-observability.json`, `smart-factory-api` |

**Verification checklist**
- [ ] `docker compose down -v` (old database volume uses the previous names and credentials)
- [ ] `ruff check app tests` and `pytest` pass
- [ ] `docker compose up -d --build` shows all 6 services up
- [ ] Prometheus targets are `UP` and Loki returns `{service="factory-api"}` logs
- [ ] Both Grafana dashboards show data
- [ ] All incident scenarios and recovery re-tested
