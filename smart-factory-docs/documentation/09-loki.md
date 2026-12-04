# 9. Loki & Log Collection

## Architecture

1. `app/logging/structured.py` formats every log line as single-line JSON on `stdout` with fields: `timestamp`, `level`, `service` (`factory-api`), `logger`, `event`, `message`, and optional domain fields (`machine_id`, `order_id`, `mode`, `error`, `latency_ms`).
2. `log-collector` (`grafana/promtail:3.1.1`) discovers containers labeled `logging=promtail` via `/var/run/docker.sock`.
3. Promtail's pipeline parses the Docker log wrapper and JSON payload, promoting `level`, `service`, and `event` to Loki labels, and pushes streams to `http://loki:3100/loki/api/v1/push`.

## LogQL Examples

```logql
# All logs from factory-api
{service="factory-api"}

# All ERROR logs
{service="factory-api", level="ERROR"}

# Database timeout / query errors
{service="factory-api", level="ERROR"} |= "database"

# Machine unavailability & failures
{service="factory-api"} |~ "machine_unavailable|production_failed"

# Count errors per minute
sum by (event) (count_over_time({service="factory-api", level="ERROR"}[1m]))
```
