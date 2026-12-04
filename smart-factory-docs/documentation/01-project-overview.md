# 1. Project Overview

## Project Objective

The **Smart Factory Platform — DevOps & Observability** project demonstrates how a small containerized application can be continuously tested, built, deployed, monitored, and diagnosed using modern DevOps and observability tools.

The FastAPI application itself is **intentionally simple**: it simulates virtual factory machines, production orders, production events, and controlled failure modes. The primary engineering focus is the **DevOps, CI/CD, containerization, metrics, centralized logging, alerting, and incident analysis** infrastructure surrounding it.

## Problem Being Solved

In production environments, knowing *that* a service is failing is not enough—teams also need to know *why* it is failing and verify *when* it has recovered. This project demonstrates how **metrics (Prometheus)**, **logs (Loki)**, and **dashboards (Grafana)** work together to detect anomalies, pinpoint root causes, and validate recovery.

## Scope & Intentional Non-Goals

**Included:**
- FastAPI REST API + background simulation engine
- PostgreSQL persistence for machines, orders, and production events
- Automated unit, API, and integration tests with `pytest` and `ruff`
- Docker & Docker Compose multi-service orchestration
- Prometheus metrics scraping and alert rules
- Structured JSON logging collected by Promtail and stored in Loki
- Provisioned Grafana dashboards combining metrics and logs
- GitHub Actions CI/CD pipeline

**Intentionally Excluded:**
- Frontend UI, mobile apps, or a full MES/ERP system
- User authentication or payment processing
- Physical machines, sensors, PLC/SCADA, or IoT integrations
- Machine learning or complex microservice topologies

## Technology Stack

| Technology | Role |
|---|---|
| **Python 3.12 & FastAPI** | Lightweight REST API and async simulation engine |
| **PostgreSQL 16** | Relational database for machines, orders, and events |
| **Pytest & Ruff** | Automated unit/API/integration testing and linting |
| **Docker & Docker Compose** | Container packaging, networking, volumes, and health checks |
| **Prometheus** | Time-series metrics collection (`/metrics`) and alert evaluation |
| **Promtail & Loki** | Container log collection and centralized log storage |
| **Grafana** | Unified dashboards and visualization for Prometheus + Loki |
| **Git & GitHub Actions** | Version control and automated CI/CD pipeline |
