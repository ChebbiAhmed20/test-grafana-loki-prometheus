# 14. Installation Guide

## Prerequisites

- **OS:** Windows 10/11, macOS, or Linux
- **Git:** `git --version`
- **Docker & Docker Compose:** Docker Desktop or Docker Engine + Compose v2 (`docker compose version`)
- **Python 3.12+** (only needed for running `pytest` / `ruff` outside Docker)
- **Available Ports:** `8000` (API), `5433` (PostgreSQL host port), `9090` (Prometheus), `3100` (Loki), `3000` (Grafana)

## 1. Clone the Repository

```bash
git clone <repository-url>
cd project
```

## 2. Configure Environment

```bash
cp .env.example .env
```
(On Windows PowerShell: `Copy-Item .env.example .env`)

## 3. Start the Complete Stack

```bash
docker compose up -d --build
```

## 4. Verify Running Containers

```bash
docker compose ps
```
All six services (`factory-postgres`, `factory-api`, `factory-prometheus`, `factory-loki`, `factory-promtail`, `factory-grafana`) should be `Up` (with `factory-postgres` and `factory-api` showing `healthy`).

## 5. Verify Each Service

- **API Health:** `curl http://localhost:8000/health` -> `{"status":"healthy","database":"connected","simulation_mode":"normal"}`
- **API Metrics:** `curl http://localhost:8000/metrics`
- **Prometheus:** Open `http://localhost:9090/targets` and verify `factory-api` is `UP`.
- **Loki:** `curl http://localhost:3100/ready` -> `ready`
- **Grafana:** Open `http://localhost:3000`, log in with `admin` / `admin`, and open **Dashboards -> Smart Factory Platform -> Smart Factory Platform - Observability**.
