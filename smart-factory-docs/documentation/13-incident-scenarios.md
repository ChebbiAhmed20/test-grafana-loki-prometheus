# 13. Incident Scenarios (Runbooks)

## Incident 1 — High Traffic

1. **Trigger:**
   ```bash
   curl -X POST http://localhost:8000/simulation/high-traffic
   ```
   (Optionally send concurrent requests to `/orders` or `/machines`.)
2. **Expected Metrics:** `simulation_events_total{mode="high_traffic"}` and `orders_total` spike; `http_request_duration_seconds` rises to 150–450 ms; `http_errors_total` increases (~7%).
3. **Expected Logs:** `WARNING` logs with `event="high_traffic_detected"`.
4. **Grafana:** Panel 1 (Request Rate), Panel 3 (API Latency), and Panel 2 (Error Rate) rise; Panel 7 shows `high_traffic_detected` warnings.
5. **Investigate:** Check Panel 1 & Panel 3, then filter Loki with `{service="factory-api", level="WARNING"}`.
6. **Recover:** `curl -X POST http://localhost:8000/simulation/reset`

---

## Incident 2 — Database Failure

1. **Trigger:**
   ```bash
   curl -X POST http://localhost:8000/simulation/database-failure
   curl -X POST http://localhost:8000/orders -H "Content-Type: application/json" -d '{"product_id":"PROD-1"}'
   ```
2. **Expected Metrics:** `database_errors_total{error_type="connection_timeout"}` spikes; HTTP `500` responses increase `http_errors_total`.
3. **Expected Logs:** `ERROR` logs with `event="database_timeout"` and `event="order_processing_failed"`.
4. **Grafana:** Panel 2 (HTTP Error Rate) and Panel 6 (Database Errors) spike; `DatabaseErrorSpike` alert fires.
5. **Investigate:** Check Panel 6 in Grafana, then query Loki: `{service="factory-api", level="ERROR"} |= "database"`.
6. **Recover:** `curl -X POST http://localhost:8000/simulation/reset`
7. **Verify Recovery:** `GET /health` shows `"database": "connected"`, `POST /orders` returns `201`, and Panel 6 error rate drops to 0.

---

## Incident 3 — Machine Failure

1. **Trigger:**
   ```bash
   curl -X POST http://localhost:8000/simulation/machine-failure
   ```
2. **Expected Metrics:** `offline_machines` jumps by up to 15; `active_machines` drops; `production_failures_total` increases.
3. **Expected Logs:** `WARNING` logs with `event="machine_unavailable"` and `ERROR` logs with `event="production_failed"`.
4. **Grafana:** Panel 4 shows `offline_machines > 10` (`HighOfflineMachines` alert condition); Panel 5 shows failed production runs rising.
5. **Recover:** `curl -X POST http://localhost:8000/simulation/reset` (restores all machines to `IDLE`).

---

## Incident 4 — High API Latency

1. **Trigger:**
   ```bash
   curl -X POST http://localhost:8000/simulation/high-latency
   curl http://localhost:8000/orders
   ```
2. **Expected Metrics:** `http_request_duration_seconds` rises to 500–2000 ms (`HighApiLatency` alert fires when > 500 ms).
3. **Expected Logs:** `WARNING` logs with `event="high_latency"` and `latency_ms`.
4. **Recover:** `curl -X POST http://localhost:8000/simulation/reset`
