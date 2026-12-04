# 5. Application

## Directory Structure

```text
app/
├── main.py                    # FastAPI app, lifespan, HTTP metrics middleware
├── config.py                  # Pydantic Settings loaded from environment/.env
├── database.py                # SQLAlchemy engine, SessionLocal, SimulatedDatabaseError
├── api/
│   └── routes.py              # REST endpoints
├── models/
│   └── domain.py              # Machine, Order, ProductionEvent ORM models
├── schemas/
│   └── domain.py              # Pydantic request/response schemas
├── services/
│   └── production_service.py  # Business logic + DB metric/log instrumentation
├── simulation/
│   ├── state.py               # ModeProfile definitions and SimulationState
│   └── engine.py              # Async background simulation_loop
├── metrics/
│   └── prometheus.py          # Prometheus Counters, Gauges, Histograms
└── logging/
    └── structured.py          # StructuredJsonFormatter and log_event()
```

## API Endpoints

### `GET /health`
- **Purpose:** Verify API liveness and database connectivity.
- **Response (`200 OK`):**
```json
{
  "status": "healthy",
  "database": "connected",
  "simulation_mode": "normal"
}
```

### `GET /machines` & `GET /machines/{machine_id}`
- **Purpose:** List all virtual machines (optional `status_filter` query param) or fetch one machine (e.g., `M001`).
- **Errors:** `404` if machine not found; `500` during `database_failure` simulation.

### `GET /orders` & `GET /orders/{order_id}`
- **Purpose:** List recent orders (default `limit=100`) or fetch a specific order.
- **Errors:** `404` if order not found; `500` during `database_failure` simulation.

### `POST /orders`
- **Purpose:** Create a new order and assign an `IDLE` machine.
- **Request:** `{"product_id": "PROD-1001"}`
- **Response (`201 Created`):** Order object with `order_id`, `machine_id`, `status="ASSIGNED"`.

### `POST /productions`
- **Purpose:** Mark an order as `COMPLETED` (`success: true`) or `FAILED` (`success: false`).
- **Request:** `{"order_id": "ORD-XXXXXXXX", "success": true}`
- **Response (`200 OK`):** `ProductionResponse` with updated status.

### `GET /metrics`
- **Purpose:** Expose Prometheus metrics in text exposition format.

### Simulation Endpoints
- `GET /simulation/status`
- `POST /simulation/normal`
- `POST /simulation/high-traffic`
- `POST /simulation/database-failure`
- `POST /simulation/machine-failure`
- `POST /simulation/high-latency`
- `POST /simulation/reset`
