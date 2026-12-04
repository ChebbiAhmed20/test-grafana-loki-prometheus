# Smart Factory Platform — Documentation

Welcome to the technical documentation for the **Smart Factory Platform — DevOps & Observability** project.

## Documentation Index

1. [Project Overview](01-project-overview.md) — Objectives, scope, non-goals, and technology roles.
2. [Architecture](02-architecture.md) — System components, ports, Docker network, volumes, monitoring, logging, and CI/CD.
3. [Development Flow](03-development-flow.md) — Branching, local development, testing, linting, and deployment workflow.
4. [Data Flow](04-data-flow.md) — Business data, Prometheus metrics, Loki logs, and incident correlation flows.
5. [Application](05-application.md) — FastAPI structure, endpoints, models, services, metrics, and logging.
6. [Docker](06-docker.md) — `Dockerfile`, `compose.yml`, services, volumes, health checks, and lifecycle commands.
7. [Prometheus](07-prometheus.md) — Scrape configuration, exposed metrics, alert rules, and PromQL examples.
8. [Grafana](08-grafana.md) — Provisioned data sources, dashboards, panels, and alert thresholds.
9. [Loki](09-loki.md) — Structured JSON logs, Promtail collection, labels, and LogQL queries.
10. [CI/CD](10-cicd.md) — GitHub Actions pipeline stages, triggers, and smoke verification.
11. [Testing](11-testing.md) — Unit, API, integration, container, and observability verification.
12. [Simulation](12-simulation.md) — Simulation engine modes, parameters, and control endpoints.
13. [Incident Scenarios](13-incident-scenarios.md) — Step-by-step runbooks for high traffic, DB failure, machine failure, high latency, and recovery.
14. [Installation](14-installation.md) — From-zero setup guide for a clean machine.
15. [Configuration](15-configuration.md) — Reference for `.env`, `compose.yml`, `Dockerfile`, Prometheus, Loki, Promtail, Grafana, and CI.
16. [Troubleshooting](16-troubleshooting.md) — Common issues, diagnostics, and fixes.
17. [Commands Reference](17-commands-reference.md) — Quick reference for Git, Docker, Compose, pytest, curl, PromQL, and LogQL.
18. [Implementation Log](18-implementation-log.md) — Chronological record of what was built, verified, and fixed.
