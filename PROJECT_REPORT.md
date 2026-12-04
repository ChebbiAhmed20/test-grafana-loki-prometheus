# Smart Factory Platform — Full Architecture, Setup, Configuration & Testing Report

A containerized **FastAPI** application simulating a Smart Factory (`M001`–`M050` machines across `LINE-A`–`LINE-E`, manufacturing jobs, production runs, and controlled failure modes) built to demonstrate end-to-end **DevOps, CI/CD, containerization, Prometheus metrics, Loki centralized logging, Grafana visualization, and incident diagnosis**.

---

## 1. Complete System Architecture (Single Diagram)

```mermaid
flowchart TB
    Dev["Developer (Git Push / PR)"] -->|"git push"| GH["GitHub Repository"]
    GH -->|"Trigger"| CI["GitHub Actions CI/CD (.github/workflows/ci.yml)"]

    subgraph CICD["CI/CD Pipeline"]
        direction LR
        Lint["1. Ruff Lint & Pytest (SQLite)"] --> PGTest["2. PostgreSQL 16 Integration Test"] --> DockerBuild["3. Docker Build & Compose Smoke Test"]
    end

    CI --> Lint

    subgraph Host["Host Machine (Docker Compose - factory-network)"]
        direction TB

        subgraph AppLayer["Application & Data Tier"]
            API["FastAPI App + Simulation Engine<br/>Container: factory-api<br/>Internal: :8000 | Host: :8000"]
            DB[("PostgreSQL 16<br/>Container: factory-postgres<br/>Internal: :5432 | Host: :5433<br/>Volume: postgres_data")]
            API -->|"SQLAlchemy (psycopg2)<br/>database:5432"| DB
        end

        subgraph ObsLayer["Observability Tier"]
            Prom["Prometheus v2.54.1<br/>Container: factory-prometheus<br/>Internal: :9090 | Host: :9090<br/>Volume: prometheus_data"]
            Promtail["Promtail v3.1.1 (Log Collector)<br/>Container: factory-promtail<br/>Mounts: /var/run/docker.sock"]
            Loki["Loki v3.1.1<br/>Container: factory-loki<br/>Internal: :3100 | Host: :3100<br/>Volume: loki_data"]
            Grafana["Grafana v11.2.2<br/>Container: factory-grafana<br/>Internal: :3000 | Host: :3000<br/>Volume: grafana_data"]

            Prom -->|"Scrapes GET /metrics every 5s<br/>http://api:8000/metrics"| API
            API -->|"JSON stdout logs<br/>label: logging=promtail"| Promtail
            Promtail -->|"Pushes parsed logs<br/>http://loki:3100/loki/api/v1/push"| Loki
            Grafana -->|"PromQL Queries<br/>http://prometheus:9090"| Prom
            Grafana -->|"LogQL Queries<br/>http://loki:3100"| Loki
        end
    end

    User["Engineer / Browser / curl"] -->|":8000"| API
    User -->|":9090"| Prom
    User -->|":3000"| Grafana
    User -->|":3100"| Loki
```

---

## 2. Project File Tree & Folder Breakdown

```text
project/
├── .env.example                                  # Template environment variables for Compose & local dev
├── .gitignore                                    # Ignores .venv, __pycache__, .env, *.db, IDE caches
├── compose.yml                                   # 6-service Docker Compose stack, volumes, and factory-network
├── pyproject.toml                                # Pytest testpaths/pythonpath and Ruff lint rules
├── requirements.txt                              # Python runtime, testing, and linting dependencies
├── README.md                                     # Quick-start overview and endpoint summary
├── PROJECT_REPORT.md                             # This complete architecture, setup, and testing report
│
├── .github/
│   └── workflows/
│       └── ci.yml                                # GitHub Actions CI/CD pipeline (lint, pytest, PG test, Docker smoke)
│
├── app/                                          # FastAPI application source code
│   ├── __init__.py                               # Package marker
│   ├── main.py                                   # FastAPI entry point, lifespan (DB init + sim loop), HTTP metrics middleware
│   ├── config.py                                 # Pydantic Settings loaded from environment / .env
│   ├── database.py                               # SQLAlchemy engine, SessionLocal, SimulatedDatabaseError, health check
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py                             # REST endpoints (/health, /machines, /jobs, /production, /metrics, /simulation/*)
│   ├── models/
│   │   ├── __init__.py
│   │   └── domain.py                             # ORM models: Machine, ProductionJob, ProductionEvent
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── domain.py                             # Pydantic request/response schemas
│   ├── services/
│   │   ├── __init__.py
│   │   └── factory_service.py                    # Business logic, DB latency/error instrumentation, machine seeding & recovery
│   ├── simulation/
│   │   ├── __init__.py
│   │   ├── state.py                              # ModeProfile definitions (normal, high_load, database_failure, machine_failure, high_latency)
│   │   └── engine.py                             # Async background simulation_loop generating jobs & runs
│   ├── metrics/
│   │   ├── __init__.py
│   │   └── prometheus.py                         # Prometheus Counters, Gauges, and Histograms
│   └── logging/
│       ├── __init__.py
│       └── structured.py                         # StructuredJsonFormatter emitting JSON logs to stdout
│
├── docker/
│   └── Dockerfile                                # Multi-layer Python 3.12-slim image, non-root appuser, /health HEALTHCHECK
│
├── monitoring/                                   # Observability stack configurations
│   ├── prometheus/
│   │   ├── prometheus.yml                        # Scrape config (factory-api every 5s, prometheus self-scrape)
│   │   └── alert_rules.yml                       # Alert rules (HighHttpErrorRate, HighApiLatency, HighOfflineMachines, DatabaseErrorSpike)
│   ├── loki/
│   │   └── loki-config.yml                       # Loki TSDB v13 filesystem storage configuration
│   ├── promtail/
│   │   └── promtail-config.yml                   # Docker service discovery (logging=promtail) + JSON label extraction
│   └── grafana/
│       ├── provisioning/
│       │   ├── datasources/datasources.yml       # Auto-provisions Prometheus and Loki datasources
│       │   └── dashboards/dashboards.yml         # Auto-loads dashboards from /var/lib/grafana/dashboards
│       └── dashboards/
│           ├── smart-factory-observability.json  # Main 7-panel observability dashboard (metrics + Loki logs)
│           └── logs-and-incidents.json           # Log volume, simulation modes, ERROR & WARNING log streams
│
├── tests/                                        # Automated test suite
│   ├── conftest.py                               # SQLite test fixtures, DB reset, TestClient
│   ├── unit/
│   │   └── test_factory_service.py               # Unit tests for machine seeding, job assignment, runs, failure injection
│   ├── api/
│   │   └── test_endpoints.py                     # API tests for all REST & simulation endpoints
│   └── integration/
│       └── test_db_and_simulation.py             # Simulation tick persistence & live PostgreSQL connectivity test
│
└── smart-factory-docs/                           # Reference Smart Factory documentation & guides
```

### What Each Folder Holds
- **`app/`**: All FastAPI application code—API routes, SQLAlchemy models, Pydantic schemas, factory business logic, Prometheus metrics, JSON logging, and the async simulation engine.
- **`docker/`**: Container build definition (`Dockerfile`) using `python:3.12-slim` with `curl` installed for container health checks and a non-root `appuser`.
- **`monitoring/`**: All configuration-as-code for Prometheus scraping/alerts, Loki log storage, Promtail Docker log collection, and Grafana provisioned datasources + dashboards.
- **`tests/`**: Isolated unit tests, FastAPI `TestClient` endpoint tests, and database/simulation integration tests.
- **`.github/workflows/`**: Automated CI/CD pipeline executing on pushes and pull requests to `main` and `develop`.

---

## 3. Connections, Ports & Network Diagram

All 6 containers share the `factory-network` Docker bridge network and communicate by **service name** (no hardcoded IPs).

```mermaid
flowchart LR
    subgraph External["Host Ports (localhost)"]
        H8000["localhost:8000"]
        H5433["localhost:5433"]
        H9090["localhost:9090"]
        H3100["localhost:3100"]
        H3000["localhost:3000"]
    end

    subgraph Network["Docker Network: factory-network"]
        API["api (factory-api :8000)"]
        DB["database (factory-postgres :5432)"]
        PROM["prometheus (factory-prometheus :9090)"]
        PROMTAIL["log-collector (factory-promtail :9080)"]
        LOKI["loki (factory-loki :3100)"]
        GRAF["grafana (factory-grafana :3000)"]
    end

    H8000 --> API
    H5433 --> DB
    H9090 --> PROM
    H3100 --> LOKI
    H3000 --> GRAF

    API -->|"TCP 5432 (PostgreSQL)"| DB
    PROM -->|"HTTP GET /metrics (5s)"| API
    PROMTAIL -->|"Docker Socket /var/run/docker.sock"| API
    PROMTAIL -->|"HTTP POST /loki/api/v1/push"| LOKI
    GRAF -->|"HTTP PromQL :9090"| PROM
    GRAF -->|"HTTP LogQL :3100"| LOKI
```

| Service | Container Name | Internal Address | Host Port | Persistent Volume |
|---|---|---|---|---|
| `api` | `factory-api` | `http://api:8000` | `8000` | — |
| `database` | `factory-postgres` | `database:5432` | `5433` | `postgres_data` |
| `prometheus` | `factory-prometheus` | `http://prometheus:9090` | `9090` | `prometheus_data` |
| `loki` | `factory-loki` | `http://loki:3100` | `3100` | `loki_data` |
| `log-collector` | `factory-promtail` | `http://log-collector:9080` | — | — |
| `grafana` | `factory-grafana` | `http://grafana:3000` | `3000` | `grafana_data` |

---

## 4. Full Setup Guide (Cloning from GitHub)

### Prerequisites
- **Git** (`git --version`)
- **Docker & Docker Compose v2** (Docker Desktop on Windows/macOS, or Docker Engine + Compose plugin on Linux)
- **Python 3.12+** (only needed if running `pytest` / `ruff` locally outside Docker)
- **Free Host Ports:** `8000`, `5433`, `9090`, `3100`, `3000`

### Step 1 — Clone the Repository
```bash
git clone <your-github-repo-url>
cd project
```

### Step 2 — Create `.env` from `.env.example`
**Linux / macOS:**
```bash
cp .env.example .env
```
**Windows PowerShell:**
```powershell
Copy-Item .env.example .env
```

### Step 3 — Build and Start the Entire Stack
```bash
docker compose up -d --build
```

### Step 4 — Verify All 6 Containers Are Running
```bash
docker compose ps
```
`factory-postgres` and `factory-api` should report **`healthy`**, and `factory-prometheus`, `factory-loki`, `factory-promtail`, and `factory-grafana` should report **`Up`**.

---

## 5. Configuration Guide

### Environment Variables (`.env`)
| Variable | Default | Purpose |
|---|---|---|
| `FASTAPI_ENV` | `development` (`production` in Compose) | Runtime environment label |
| `LOG_LEVEL` | `INFO` | Minimum log level (`INFO`, `WARNING`, `ERROR`) |
| `APP_PORT` | `8000` | Host port mapped to FastAPI `:8000` |
| `POSTGRES_USER` | `factory_user` | PostgreSQL username |
| `POSTGRES_PASSWORD` | `factory_pass` | PostgreSQL password |
| `POSTGRES_DB` | `factory_db` | PostgreSQL database name |
| `POSTGRES_HOST_PORT` | `5433` | Host port mapped to PostgreSQL `:5432` (avoids conflict with local Postgres on `5432`) |
| `DATABASE_URL` | `postgresql://factory_user:factory_pass@database:5432/factory_db` | Connection string used by SQLAlchemy |
| `INITIAL_MACHINE_COUNT` | `50` | Number of virtual machines seeded on startup (`M001`–`M050`) |
| `SIMULATION_ENABLED` | `true` | Enables/disables background simulation ticks |
| `SIMULATION_MODE` | `normal` | Initial mode (`normal`, `high_load`, `database_failure`, `machine_failure`, `high_latency`) |
| `PROMETHEUS_PORT` | `9090` | Host port for Prometheus UI |
| `GRAFANA_PORT` | `3000` | Host port for Grafana UI |
| `LOKI_PORT` | `3100` | Host port for Loki HTTP API |
| `GRAFANA_ADMIN_USER` | `admin` | Grafana login username |
| `GRAFANA_ADMIN_PASSWORD` | `admin` | Grafana login password |

### Key Configuration Files
- **`compose.yml`**: Defines service dependencies (`api` waits for `database` `service_healthy`), mounts monitoring configs as `:ro`, attaches `logging: "promtail"` label to `api`, and persists data in named volumes.
- **`monitoring/prometheus/prometheus.yml`**: Scrapes `api:8000/metrics` every `5s` and loads `alert_rules.yml`.
- **`monitoring/prometheus/alert_rules.yml`**: Evaluates 4 alerts (`HighHttpErrorRate > 5%`, `HighApiLatency > 500ms`, `HighOfflineMachines > 10`, `DatabaseErrorSpike > 5/min`).
- **`monitoring/promtail/promtail-config.yml`**: Uses `docker_sd_configs` on `/var/run/docker.sock` to discover containers with `logging=promtail`, parses JSON logs, and promotes `level`, `service`, and `event` to Loki labels.
- **`monitoring/grafana/provisioning/`**: Automatically configures `Prometheus` and `Loki` datasources and loads both JSON dashboards into the **Smart Factory Platform** folder on startup.

---

## 6. How to Test Everything

### A. Automated Tests & Linting (Local Python Environment)
```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# 1. Run linter
ruff check app tests

# 2. Run unit, API, and simulation tests (SQLite)
pytest

# 3. Run full suite including live PostgreSQL connectivity (requires Compose stack running)
# Windows PowerShell:
$env:INTEGRATION_DB_URL="postgresql+psycopg2://factory_user:factory_pass@localhost:5433/factory_db"
pytest
```

### B. Manual API Testing (`curl` / Swagger UI)
Open interactive docs at `http://localhost:8000/docs`, or run:
```bash
# Health check
curl http://localhost:8000/health

# List seeded factory machines (M001-M050)
curl http://localhost:8000/machines

# Create a production job
curl -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{"product_code":"PROD-TEST-1"}'

# Complete a production run (replace JOB-XXXXXXXX with returned job_id)
curl -X POST http://localhost:8000/production \
  -H "Content-Type: application/json" \
  -d '{"job_id":"JOB-XXXXXXXX","passed":true}'
```

### C. Verify Prometheus, Loki & Grafana
1. **Prometheus (`http://localhost:9090`):**
   - Go to **Status → Targets** and verify `factory-api` is **UP**.
   - Query `active_machines`, `offline_machines`, or `sum(rate(http_requests_total[1m]))`.
2. **Loki (`http://localhost:3100`):**
   - Check readiness: `curl http://localhost:3100/ready` -> `ready`
   - Check labels: `curl http://localhost:3100/loki/api/v1/labels`
3. **Grafana (`http://localhost:3000`):**
   - Log in with `admin` / `admin`.
   - Open **Dashboards → Smart Factory Platform → Smart Factory Platform - Observability**.
   - Set time range to **Last 15 minutes** and refresh to **5s**.

### D. Incident Simulation & Recovery Verification
Trigger each incident and observe metrics (Prometheus) + logs (Loki) in Grafana:

1. **Database Failure:**
   ```bash
   curl -X POST http://localhost:8000/simulation/database-failure
   curl -X POST http://localhost:8000/jobs -H "Content-Type: application/json" -d '{"product_code":"PROD-ERR"}'
   ```
   *Expected:* HTTP `500`, `database_errors_total` and `http_errors_total` spike, Loki receives `ERROR` logs (`database_timeout`, `job_processing_failed`).

2. **Machine Failure:**
   ```bash
   curl -X POST http://localhost:8000/simulation/machine-failure
   ```
   *Expected:* `offline_machines` increases by 15 (`HighOfflineMachines` alert condition), Loki shows `machine_unavailable` warnings.

3. **High Load & High Latency:**
   ```bash
   curl -X POST http://localhost:8000/simulation/high-load
   curl -X POST http://localhost:8000/simulation/high-latency
   curl http://localhost:8000/jobs
   ```
   *Expected:* Request rate spikes during `high-load`; API latency jumps to `500–2000 ms` during `high-latency` with `high_latency` warnings in Loki.

4. **Recover System:**
   ```bash
   curl -X POST http://localhost:8000/simulation/reset
   curl http://localhost:8000/health
   ```
   *Expected:* All failed/offline machines return to `IDLE`, `POST /jobs` returns HTTP `201`, and Grafana panels return to baseline.
