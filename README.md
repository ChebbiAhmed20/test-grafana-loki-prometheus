# Smart Factory Platform — DevOps & Observability

A containerized FastAPI application simulating a smart factory (production lines, machines `M001`–`M050`, manufacturing jobs, and defect/machine-failure simulation), built to demonstrate modern **DevOps, CI/CD, monitoring, centralized logging, alerting, and incident diagnosis**.

## Architecture

- **FastAPI (`api`)**: Simulated factory REST API + background production simulation engine (`:8000`)
- **PostgreSQL (`database`)**: Persistent storage for factory machines, production jobs, and production events (`:5433` host -> `:5432` container)
- **Prometheus (`prometheus`)**: Scrapes `/metrics` every 5s and evaluates alert rules (`:9090`)
- **Loki (`loki`) + Promtail (`log-collector`)**: Collects structured JSON logs from Docker containers (`:3100`)
- **Grafana (`grafana`)**: Unified dashboards for metrics and logs (`:3000`, default login `admin` / `admin`)

## Quick Start

```bash
cp .env.example .env
docker compose up -d --build
docker compose ps
```

Verify the services:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/metrics
```

Open Grafana at `http://localhost:3000` and navigate to **Dashboards -> Smart Factory Platform -> Smart Factory Platform - Observability**.

## API & Incident Simulation Endpoints

- `GET /health` — API & database health check
- `GET /machines`, `GET /machines/{machine_id}` — Virtual factory machines (`M001`–`M050`)
- `GET /jobs`, `GET /jobs/{job_id}`, `POST /jobs` — Production jobs
- `POST /production` — Complete or mark defective a production run
- `POST /simulation/normal` — Normal factory load (~1% defect rate, 50–100 ms latency)
- `POST /simulation/high-load` — High-load burst (~7% defect rate, elevated throughput)
- `POST /simulation/database-failure` — Simulated database timeouts & query errors
- `POST /simulation/machine-failure` — Marks factory machines `FAILED` / `OFFLINE`
- `POST /simulation/high-latency` — Artificial 500–2000 ms latency
- `POST /simulation/reset` — Restores normal mode and recovers all machines

## Testing

```bash
ruff check app tests
pytest
```
