# 8. Grafana

## Provisioning

Grafana (`http://localhost:3000`, default credentials `admin` / `admin`) is automatically provisioned at startup via files in `monitoring/grafana/provisioning/`:

- **Datasources** (`datasources/datasources.yml`):
  - `Prometheus` (`uid: prometheus`, `http://prometheus:9090`, default)
  - `Loki` (`uid: loki`, `http://loki:3100`)
- **Dashboards** (`dashboards/dashboards.yml`):
  - Loads JSON dashboards from `/var/lib/grafana/dashboards` into folder **Smart Factory Platform**.

## Dashboards

### 1. `Smart Factory Platform - Observability` (`smart-factory-observability.json`)
| Panel | Data Source | Query / Metric | Purpose |
|---|---|---|---|
| **Panel 1 — Request Rate** | Prometheus | `sum(rate(http_requests_total[1m]))` | Detect traffic spikes |
| **Panel 2 — HTTP Error Rate (%)** | Prometheus | `(sum(rate(http_errors_total[1m])) / clamp_min(sum(rate(http_requests_total[1m])), 0.001)) * 100` | Detect HTTP 4xx/5xx anomalies |
| **Panel 3 — API Latency (ms)** | Prometheus | Avg & p95 from `http_request_duration_seconds` | Detect slow responses |
| **Panel 4 — Active & Offline Machines** | Prometheus | `active_machines`, `offline_machines` | Monitor machine availability |
| **Panel 5 — Productions** | Prometheus | `productions_total`, `production_failures_total` | Track production throughput & failures |
| **Panel 6 — Database Errors (/min)** | Prometheus | `sum by (error_type) (rate(database_errors_total[1m]) * 60)` | Spot database outages |
| **Panel 7 — Application Logs** | Loki | `{service="factory-api"}` | Correlate metrics with live logs |

### 2. `Smart Factory Platform - Logs & Incidents` (`logs-and-incidents.json`)
Displays log volume by `level`, simulation events by `mode`, and dedicated panels for `ERROR` and `WARNING` logs.
