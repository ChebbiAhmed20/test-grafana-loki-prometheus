# 11. Testing

## Test Levels

| Level | Location | Purpose | Command |
|---|---|---|---|
| **Lint** | `app/`, `tests/` | Enforce style and import cleanliness | `ruff check app tests` |
| **Unit Tests** | `tests/unit/test_production_service.py` | Test machine seeding, order creation, production completion/failure, DB error injection | `pytest tests/unit/` |
| **API Tests** | `tests/api/test_endpoints.py` | Test all HTTP endpoints (`/health`, `/machines`, `/orders`, `/productions`, `/metrics`, `/simulation/*`) | `pytest tests/api/` |
| **Integration Tests** | `tests/integration/test_db_and_simulation.py` | Test simulation tick persistence and live PostgreSQL connectivity | `pytest tests/integration/` |

## Running Tests Locally

```bash
.venv\Scripts\activate
ruff check app tests
pytest
```

To run the live PostgreSQL integration test against the Docker Compose database:
```bash
$env:INTEGRATION_DB_URL="postgresql://factory_user:factory_pass@localhost:5433/factory_db"
pytest tests/integration/
```

## Monitoring & Logging Verification

1. **Prometheus**: `curl http://localhost:8000/metrics` returns Prometheus counters/gauges/histograms; `http://localhost:9090/targets` shows `factory-api` as `UP`.
2. **Loki**: Query `http://localhost:3100/loki/api/v1/labels` to verify `service`, `level`, and `event` labels are present.
3. **Grafana**: Open `http://localhost:3000` and verify all 7 panels in **Smart Factory Platform - Observability** populate with live data.
