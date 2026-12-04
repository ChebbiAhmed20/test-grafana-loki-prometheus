# 7. Prometheus

## Overview

Prometheus scrapes `http://api:8000/metrics` every **5 seconds** (configured in `monitoring/prometheus/prometheus.yml`) and evaluates alert rules in `monitoring/prometheus/alert_rules.yml` every **15 seconds**.

## Exposed Application Metrics

### HTTP Metrics
| Metric | Type | Labels | Description |
|---|---|---|---|
| `http_requests_total` | Counter | `method`, `endpoint`, `status` | Total HTTP requests handled |
| `http_request_duration_seconds` | Histogram | `method`, `endpoint` | Request duration in seconds |
| `http_requests_in_progress` | Gauge | `method`, `endpoint` | Active in-flight HTTP requests |
| `http_errors_total` | Counter | `method`, `endpoint`, `status` | HTTP responses with status >= 400 |

### Business Simulation Metrics
| Metric | Type | Labels | Description |
|---|---|---|---|
| `orders_total` | Counter | `status` | Orders created/updated by status |
| `productions_total` | Counter | `status` | Completed production runs (`completed`, `failed`) |
| `production_failures_total` | Counter | — | Total failed production runs |
| `active_machines` | Gauge | — | Machines in `IDLE` or `RUNNING` |
| `offline_machines` | Gauge | — | Machines in `OFFLINE` or `FAILED` |

### Database & Simulation Metrics
| Metric | Type | Labels | Description |
|---|---|---|---|
| `database_operations_total` | Counter | `operation`, `status` | DB operations (`success`, `error`) |
| `database_errors_total` | Counter | `operation`, `error_type` | DB errors by operation and error type |
| `database_operation_duration_seconds` | Histogram | `operation` | DB operation latency |
| `simulation_events_total` | Counter | `mode`, `event_type` | Simulation events generated |
| `simulation_errors_total` | Counter | `mode`, `error_type` | Simulated errors generated |

## Alert Rules (`monitoring/prometheus/alert_rules.yml`)

- **HighHttpErrorRate**: `(sum(rate(http_errors_total[1m])) / clamp_min(sum(rate(http_requests_total[1m])), 0.001)) * 100 > 5` for 30s
- **HighApiLatency**: Average latency `> 0.5s` (500 ms) for 30s
- **HighOfflineMachines**: `offline_machines > 10` for 30s
- **DatabaseErrorSpike**: `increase(database_errors_total[1m]) > 5` for 15s

## Useful PromQL Queries

```promql
# Request rate (req/s)
sum(rate(http_requests_total[1m]))

# HTTP error rate (%)
(sum(rate(http_errors_total[1m])) / clamp_min(sum(rate(http_requests_total[1m])), 0.001)) * 100

# Average API latency (ms)
(sum(rate(http_request_duration_seconds_sum[1m])) / clamp_min(sum(rate(http_request_duration_seconds_count[1m])), 0.001)) * 1000
```

## Verification

Open `http://localhost:9090/targets` and confirm `factory-api` (`http://api:8000/metrics`) shows state **UP**.
