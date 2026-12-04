# 12. Simulation Engine

## Overview

The background simulation engine (`app/simulation/engine.py`) runs asynchronously inside FastAPI's lifespan when `SIMULATION_ENABLED=true`. On each tick, it completes pending `ASSIGNED` orders and creates new orders, updating PostgreSQL, Prometheus metrics, and structured JSON logs.

## Simulation Modes (`app/simulation/state.py`)

| Mode | Endpoint | Tick Interval | Orders / Tick | Error Rate | Latency Range |
|---|---|---|---|---|---|
| `normal` | `POST /simulation/normal` | `2.0s` | `1` | `1%` | `50–100 ms` |
| `high_traffic` | `POST /simulation/high-traffic` | `0.3s` | `4` | `7%` | `150–450 ms` |
| `database_failure` | `POST /simulation/database-failure` | `1.5s` | `1` | `80%` (DB error) | `200–800 ms` |
| `machine_failure` | `POST /simulation/machine-failure` | `1.5s` | `1` | `35%` | `60–150 ms` |
| `high_latency` | `POST /simulation/high-latency` | `1.5s` | `1` | `5%` | `500–2000 ms` |

## Recovery

Calling `POST /simulation/reset` (or `POST /simulation/normal`) switches the mode back to `normal`, clears simulated database failure flags, and restores all `OFFLINE`/`FAILED` machines to `IDLE`.
