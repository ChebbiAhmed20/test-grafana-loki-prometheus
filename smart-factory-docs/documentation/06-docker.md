# 6. Docker & Docker Compose

## Why Docker Is Used

Docker packages the FastAPI application and its Python dependencies into a reproducible image (`docker/Dockerfile`), while Docker Compose orchestrates the entire six-service stack (`database`, `api`, `prometheus`, `loki`, `log-collector`, `grafana`) with a single command.

## `docker/Dockerfile`

- Base image: `python:3.12-slim`
- Installs `curl` for container health checks
- Installs Python dependencies from `requirements.txt`
- Copies `app/` into `/app` and runs as a non-root user (`appuser`)
- Exposes port `8000` and runs `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- Defines a `HEALTHCHECK` against `http://localhost:8000/health` every 15s

## `compose.yml` Services

| Service | Container | Ports | Volumes | Depends On |
|---|---|---|---|---|
| `database` | `factory-postgres` | `${POSTGRES_HOST_PORT:-5433}:5432` | `postgres_data:/var/lib/postgresql/data` | — |
| `api` | `factory-api` | `${APP_PORT:-8000}:8000` | — | `database` (`service_healthy`) |
| `prometheus` | `factory-prometheus` | `${PROMETHEUS_PORT:-9090}:9090` | `./monitoring/prometheus/*`, `prometheus_data` | `api` |
| `loki` | `factory-loki` | `${LOKI_PORT:-3100}:3100` | `./monitoring/loki/loki-config.yml`, `loki_data` | — |
| `log-collector` | `factory-promtail` | — | `/var/run/docker.sock`, `./monitoring/promtail/promtail-config.yml` | `loki` |
| `grafana` | `factory-grafana` | `${GRAFANA_PORT:-3000}:3000` | `./monitoring/grafana/*`, `grafana_data` | `prometheus`, `loki` |

## Lifecycle Commands

- `docker compose up -d --build` — Build the API image and start all services in detached mode.
- `docker compose ps` — Show running containers, health status, and port mappings.
- `docker compose logs -f api` — Stream live JSON logs from the FastAPI container.
- `docker compose restart api` — Restart the API container without recreating volumes.
- `docker compose down` — Stop and remove containers and network (preserving named volumes).
- `docker compose down -v` — Stop containers and delete persistent volumes for a clean reset.
