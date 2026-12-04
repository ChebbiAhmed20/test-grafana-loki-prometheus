# 17. Commands Reference

## Git
```bash
git status
git add .
git commit -m "Message"
git push origin main
```

## Docker & Docker Compose
```bash
docker compose up -d --build     # Build and start all services
docker compose ps                # Check service status & health
docker compose logs -f api       # Stream API JSON logs
docker compose restart api       # Restart API container
docker compose down              # Stop stack (keep volumes)
docker compose down -v           # Stop stack and remove volumes
```

## Linting & Testing
```bash
ruff check app tests             # Run linter
pytest                           # Run all unit/API/integration tests
pytest tests/unit/               # Run unit tests only
pytest tests/api/                # Run API tests only
```

## API & Simulation (`curl`)
```bash
curl http://localhost:8000/health
curl http://localhost:8000/machines
curl http://localhost:8000/orders
curl -X POST http://localhost:8000/orders -H "Content-Type: application/json" -d '{"product_id":"PROD-1001"}'
curl -X POST http://localhost:8000/simulation/high-traffic
curl -X POST http://localhost:8000/simulation/database-failure
curl -X POST http://localhost:8000/simulation/machine-failure
curl -X POST http://localhost:8000/simulation/high-latency
curl -X POST http://localhost:8000/simulation/reset
```

## PromQL & LogQL
```promql
sum(rate(http_requests_total[1m]))
(sum(rate(http_errors_total[1m])) / clamp_min(sum(rate(http_requests_total[1m])), 0.001)) * 100
active_machines
offline_machines
```
```logql
{service="factory-api"}
{service="factory-api", level="ERROR"}
```
