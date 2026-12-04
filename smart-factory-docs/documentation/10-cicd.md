# 10. CI/CD Pipeline

## Overview

The CI/CD pipeline is defined in `.github/workflows/ci.yml` and runs on every `push` or `pull_request` targeting `main` or `develop`.

## Pipeline Stages

### Stage 1: `test-and-lint` (CI)
1. **Checkout**: `actions/checkout@v4`
2. **Setup Python 3.12**: `actions/setup-python@v5` with pip caching
3. **Install dependencies**: `pip install -r requirements.txt`
4. **Lint**: `ruff check app tests`
5. **Run tests**: `pytest` against SQLite (`SIMULATION_ENABLED=false`)

### Stage 2: `integration-postgres` (CI)
Runs after `test-and-lint` using a PostgreSQL 16 service container:
```bash
pytest tests/integration/
```
Verifies real PostgreSQL connectivity (`INTEGRATION_DB_URL`).

### Stage 3: `docker-build-and-validate` (CD Smoke Verification)
Runs after `integration-postgres`:
1. `docker compose config -q` — validates `compose.yml` syntax.
2. `docker build -f docker/Dockerfile -t smart-factory-api:${{ github.sha }} .` — verifies Docker image build.
3. `docker compose up -d` followed by health checks on:
   - API: `http://localhost:8000/health` and `/metrics`
   - Prometheus: `http://localhost:9090/-/healthy`
   - Loki: `http://localhost:3100/ready`
   - Grafana: `http://localhost:3000/api/health`
4. `docker compose down -v` — cleans up ephemeral CI containers.
