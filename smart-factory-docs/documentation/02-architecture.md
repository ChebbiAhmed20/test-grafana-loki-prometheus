# 2. Architecture

## System Overview

All runtime services run inside Docker containers connected on a shared bridge network (`devops-network`) and communicate by Docker Compose service name.

```mermaid
flowchart TD
    Dev[Developer] -->|git push| Git[GitHub Repository]
    Git -->|trigger| CI[GitHub Actions CI/CD]
    CI -->|pytest + ruff| Tests[Automated Tests]
    CI -->|docker build| Img[Docker Image]

    subgraph DockerCompose [Docker Compose - devops-network]
        API[FastAPI API :8000] -->|SQLAlchemy| DB[(PostgreSQL :5432)]
        Prom[Prometheus :9090] -->|scrape /metrics| API
        API -->|stdout JSON logs| Promtail[Promtail Log Collector]
        Promtail -->|push| Loki[Loki :3100]
        Grafana[Grafana :3000] -->|PromQL| Prom
        Grafana -->|LogQL| Loki
    end
```

## Components & Ports

| Service | Container Name | Image | Internal Port | Host Port | Purpose |
|---|---|---|---|---|---|
| `api` | `factory-api` | Built from `docker/Dockerfile` | `8000` | `8000` | FastAPI app + simulation engine |
| `database` | `factory-postgres` | `postgres:16-alpine` | `5432` | `5433` (configurable via `POSTGRES_HOST_PORT`) | Persistent relational store |
| `prometheus` | `factory-prometheus` | `prom/prometheus:v2.54.1` | `9090` | `9090` | Metrics scraping & alert rules |
| `loki` | `factory-loki` | `grafana/loki:3.1.1` | `3100` | `3100` | Log aggregation & storage |
| `log-collector` | `factory-promtail` | `grafana/promtail:3.1.1` | `9080` | — | Reads Docker logs and ships to Loki |
| `grafana` | `factory-grafana` | `grafana/grafana:11.2.2` | `3000` | `3000` | Dashboards & log/metric exploration |

## Docker Network & Volumes

- **Network**: `devops-network` (`bridge` driver). Services resolve each other via DNS names (`http://api:8000`, `http://prometheus:9090`, `http://loki:3100`, `database:5432`).
- **Named Volumes**:
  - `postgres_data` -> `/var/lib/postgresql/data`
  - `prometheus_data` -> `/prometheus`
  - `loki_data` -> `/loki`
  - `grafana_data` -> `/var/lib/grafana`

## Dependencies & Health Checks

1. `database` runs `pg_isready` every 10s.
2. `api` waits for `database` (`condition: service_healthy`) before starting, and exposes `GET /health` for its own Docker `HEALTHCHECK`.
3. `prometheus` depends on `api`; `log-collector` depends on `loki`; `grafana` depends on `prometheus` and `loki`.
