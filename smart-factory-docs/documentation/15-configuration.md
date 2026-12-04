# 15. Configuration Reference

| File | Purpose | Key Settings |
|---|---|---|
| `.env.example` / `.env` | Environment overrides for Compose and local runs | `APP_PORT=8000`, `POSTGRES_HOST_PORT=5433`, `SIMULATION_MODE=normal`, `GRAFANA_ADMIN_USER=admin` |
| `compose.yml` | Multi-container orchestration | Defines 6 services, `devops-network`, and 4 named volumes (`postgres_data`, `prometheus_data`, `loki_data`, `grafana_data`) |
| `docker/Dockerfile` | FastAPI container image | `python:3.12-slim`, non-root `appuser`, port `8000`, `/health` `HEALTHCHECK` |
| `monitoring/prometheus/prometheus.yml` | Prometheus scrape config | `scrape_interval: 5s`, targets `api:8000/metrics` |
| `monitoring/prometheus/alert_rules.yml` | Prometheus alerting rules | `HighHttpErrorRate`, `HighApiLatency`, `HighOfflineMachines`, `DatabaseErrorSpike` |
| `monitoring/loki/loki-config.yml` | Loki storage & schema | Port `3100`, TSDB `v13` filesystem storage under `/loki` |
| `monitoring/promtail/promtail-config.yml` | Promtail log collector | `docker_sd_configs` filtering `logging=promtail`, JSON extraction (`level`, `service`, `event`) |
| `monitoring/grafana/provisioning/datasources/datasources.yml` | Auto-provisioned data sources | `Prometheus` (`http://prometheus:9090`) and `Loki` (`http://loki:3100`) |
| `monitoring/grafana/provisioning/dashboards/dashboards.yml` | Dashboard auto-loader | Loads JSON dashboards from `/var/lib/grafana/dashboards` |
| `.github/workflows/ci.yml` | GitHub Actions CI/CD | Lint (`ruff`), `pytest`, PostgreSQL integration test, Docker Compose smoke test |
