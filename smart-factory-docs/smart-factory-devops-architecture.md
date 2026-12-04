# DevOps Observability Project
## Simulated Smart Factory Platform

> A small FastAPI application that simulates a factory production platform, used as the application under observation.  
> The main objective is to build and demonstrate the **DevOps, monitoring, observability, logging, CI/CD, containerization, testing, and deployment** infrastructure around it.
>
> **No physical hardware is required.** All machines, production orders, events, failures, traffic, metrics, and logs are simulated by software.

---

# 1. Project Overview

## 1.1 Project Goal

The project consists of a small simulated factory platform and a complete DevOps/observability environment around it.

The application generates realistic activity such as:

- production orders
- virtual factory machines
- production events
- successful production runs
- failed production runs
- simulated traffic
- simulated application failures
- database errors
- latency variations

The application itself remains intentionally simple.

The main work is concentrated on:

- Git
- Docker
- Docker Compose
- CI/CD
- automated testing
- Prometheus
- Grafana
- Loki
- application logging
- metrics
- dashboards
- alerts
- service monitoring
- deployment
- documentation

---

# 2. Main Objective

The project should answer the following question:

> **How can a small application be continuously tested, deployed, monitored, and diagnosed using modern DevOps and observability tools?**

The final system should allow us to:

1. Develop the application using Git.
2. Run the complete system using containers.
3. Automatically test the application.
4. Automatically build the application.
5. Automatically deploy the application.
6. Collect application and system metrics.
7. Collect application logs.
8. Visualize metrics and logs.
9. Detect abnormal behavior.
10. Investigate failures using metrics and logs.
11. Simulate production incidents.
12. Document the complete infrastructure.

---

# 3. High-Level Architecture

```text
                              Developer
                                  |
                                  | git push
                                  v
                         +-------------------+
                         | Git Repository    |
                         | GitHub / GitLab   |
                         +---------+---------+
                                   |
                                   v
                         +-------------------+
                         |   CI/CD Pipeline  |
                         +---------+---------+
                                   |
                    +--------------+--------------+
                    |                             |
                    v                             v
              Automated Tests              Docker Build
                    |                             |
                    +--------------+--------------+
                                   |
                                   v
                         +-------------------+
                         | Docker Image      |
                         | FastAPI App       |
                         +---------+---------+
                                   |
                                   v
                         +-------------------+
                         | Docker Compose    |
                         +---------+---------+
                                   |
          +------------------------+------------------------+
          |                        |                        |
          v                        v                        v
 +----------------+       +----------------+       +----------------+
 | FastAPI        |       | PostgreSQL     |       | Simulation     |
 | Application    |------>| Database       |       | Engine         |
 +-------+--------+       +----------------+       +----------------+
         |
         | metrics
         v
 +----------------+
 | Prometheus     |
 | Metrics        |
 +-------+--------+
         |
         | query
         v
 +----------------+
 | Grafana        |
 | Dashboards     |
 +----------------+

         FastAPI logs
              |
              v
       +--------------+
       | Loki         |
       | Log Storage  |
       +------+-------+
              |
              | query
              v
          Grafana
```

---

# 4. Core Components

## 4.1 FastAPI Application

The FastAPI application is the main application being deployed and monitored.

It should expose a small REST API.

Example endpoints:

```text
GET  /health
GET  /machines
GET  /machines/{machine_id}
GET  /orders
GET  /orders/{order_id}

POST /orders
POST /productions

GET  /metrics

POST /simulation/normal
POST /simulation/high-traffic
POST /simulation/database-failure
POST /simulation/machine-failure
POST /simulation/high-latency
POST /simulation/reset
```

The application should remain intentionally small.

The objective is not to build a complete factory management system (MES/ERP).

The objective is to create enough application activity to produce meaningful:

- metrics
- logs
- errors
- traffic
- latency
- failures

for the DevOps environment.

---

# 5. Simulated Factory Domain

## 5.1 Virtual Machines

The system creates virtual machines.

Example:

```text
M001
M002
M003
...
M050
```

Each machine can have a state:

```text
IDLE
RUNNING
OFFLINE
FAILED
```

Optional simulated information:

```text
machine_id
status
current_order
health_level
production_count
last_activity
```

No real sensors, PLCs, or physical machines are required.

---

# 6. Simulated Production Orders

Each order can contain:

```text
order_id
product_id
machine_id
status
created_at
completed_at
```

Possible states:

```text
CREATED
ASSIGNED
IN_PRODUCTION
COMPLETED
FAILED
CANCELLED
```

The application can automatically generate orders at a configurable rate.

Example:

```text
5 orders/minute
20 orders/minute
100 orders/minute
```

---

# 7. Simulation Engine

The simulation engine generates realistic application activity.

## 7.1 Normal Mode

Example behavior:

```text
100 requests/minute
1% simulated errors
50-100 ms average latency
normal machine activity
normal database activity
```

## 7.2 High-Traffic Mode

Example behavior:

```text
1000 requests/minute
higher application load
higher latency
increased database operations
possible request failures
```

## 7.3 Machine Failure Mode

The simulation generates:

```text
machine unavailable
production failed
machine timeout
order reassignment
```

## 7.4 Database Failure Mode

The simulation generates database errors such as:

```text
database connection timeout
database unavailable
query failure
order processing failure
```

## 7.5 Recovery Mode

The system returns to normal behavior.

This allows the project to demonstrate:

```text
Normal
   |
   v
Incident
   |
   v
Monitoring detects abnormal behavior
   |
   v
Logs help identify the cause
   |
   v
Recovery
```

---

# 8. Metrics Architecture

## 8.1 Prometheus

Prometheus is responsible for collecting and storing metrics.

The FastAPI application exposes a metrics endpoint:

```text
GET /metrics
```

Prometheus periodically scrapes this endpoint.

Architecture:

```text
FastAPI
   |
   | /metrics
   v
Prometheus
   |
   | PromQL
   v
Grafana
```

---

# 9. Application Metrics

The application should expose metrics such as:

## HTTP Metrics

```text
http_requests_total
http_request_duration_seconds
http_requests_in_progress
http_errors_total
```

## Business Simulation Metrics

```text
orders_total
productions_total
production_failures_total
active_machines
offline_machines
```

## Database Metrics

```text
database_operations_total
database_errors_total
database_operation_duration_seconds
```

## Simulation Metrics

```text
simulation_events_total
simulation_errors_total
```

---

# 10. Example Prometheus Metrics

Example:

```text
http_requests_total{method="GET",endpoint="/orders",status="200"} 1250

http_requests_total{method="POST",endpoint="/orders",status="500"} 18

productions_total{status="completed"} 980

production_failures_total 25

active_machines 43

offline_machines 7
```

Prometheus can then calculate:

- request rate
- error rate
- average latency
- failure rate
- active machines
- production rate

---

# 11. Grafana

Grafana is the main visualization platform.

It connects to:

```text
Prometheus
Loki
```

and provides dashboards.

Architecture:

```text
                 +-------------+
                 | Prometheus  |
                 +------+------+
                        |
                        |
                        v
                   +---------+
                   | Grafana |
                   +---------+
                        ^
                        |
                        |
                 +------+------+
                 |    Loki     |
                 +-------------+
```

---

# 12. Grafana Dashboard

The project should contain a main dashboard called:

> **Smart Factory Platform - Observability**

## Panel 1 — Request Rate

Shows:

```text
Requests / second
```

Example:

```text
0 ─────────────────────────────
       /\       /\
      /  \_____/  \
```

This allows us to see traffic spikes.

---

## Panel 2 — HTTP Error Rate

Shows:

```text
Percentage of failed requests
```

Example:

```text
Normal:       1%
High traffic: 7%
Failure:      20%
```

---

## Panel 3 — API Latency

Shows:

```text
Average response time
```

Example:

```text
50 ms
80 ms
120 ms
500 ms
```

A sudden increase indicates an application problem.

---

## Panel 4 — Active Machines

Shows:

```text
active machines
offline machines
```

---

## Panel 5 — Productions

Shows:

```text
successful production runs
failed production runs
```

---

## Panel 6 — Database Errors

Shows the number of database-related errors.

---

## Panel 7 — Application Logs

Grafana can display logs collected by Loki.

Example:

```text
10:32:11 INFO  Machine M021 started production
10:32:13 INFO  Order #1842 completed
10:32:15 WARNING Machine M014 unavailable
10:32:17 ERROR Database connection timeout
```

---

# 13. Loki Logging Architecture

Loki is responsible for collecting and storing logs.

The application generates structured logs.

Example:

```text
INFO
WARNING
ERROR
```

Example log:

```text
{
  "timestamp": "2026-12-04T10:32:11",
  "level": "INFO",
  "service": "factory-api",
  "event": "machine_started",
  "machine_id": "M021"
}
```

Another example:

```text
{
  "timestamp": "2026-12-04T10:32:17",
  "level": "ERROR",
  "service": "factory-api",
  "event": "database_timeout"
}
```

---

# 14. Loki Architecture

```text
FastAPI
   |
   | application logs
   v
Log Collector
   |
   v
Loki
   |
   | LogQL
   v
Grafana
```

A lightweight log collector can be used between the application/container logs and Loki.

The exact collector can be selected during implementation.

---

# 15. Log Categories

The application should generate different types of logs.

## INFO

```text
Application started
Machine assigned
Order created
Production completed
Simulation started
```

## WARNING

```text
Machine unavailable
High latency
High traffic detected
Database response slow
```

## ERROR

```text
Database connection failed
Order processing failed
Production failed
Unexpected application error
```

---

# 16. Correlation Between Metrics and Logs

One of the most important objectives of the project is demonstrating how metrics and logs complement each other.

Example:

### Step 1 — Grafana

Prometheus shows:

```text
HTTP error rate
      |
      |        /\
      |       /  \
      |______/    \____
```

The error rate suddenly increases.

### Step 2 — Investigate logs

Open the Loki panel.

You find:

```text
ERROR Database connection timeout
ERROR Database connection timeout
ERROR Order processing failed
ERROR Order processing failed
```

### Step 3 — Identify the incident

The metrics show:

> Something is wrong.

The logs show:

> What is wrong.

This is the central observability concept demonstrated by the project.

---

# 17. Docker Architecture

Every major component should run as a container.

```text
+--------------------------------------------------+
|                 Docker Compose                   |
|                                                  |
|  +----------+     +------------+                 |
|  | FastAPI  |---->| PostgreSQL |                 |
|  +----+-----+     +------------+                 |
|       |                                          |
|       | metrics                                  |
|       v                                          |
|  +-----------+                                   |
|  | Prometheus|                                   |
|  +-----+-----+                                   |
|        |                                          |
|        |                                          |
|        v                                          |
|  +-----------+                                    |
|  |  Grafana  |                                    |
|  +-----------+                                    |
|        ^                                           |
|        |                                           |
|  +-----+-----+                                    |
|  |    Loki   |                                    |
|  +-----------+                                    |
|                                                  |
+--------------------------------------------------+
```

---

# 18. Docker Compose

The project should have:

```text
docker-compose.yml
```

or:

```text
compose.yml
```

Services:

```text
api
database
prometheus
grafana
loki
log-collector
```

Each service should have:

- container name
- image
- ports
- environment variables
- volumes
- networks
- restart policy where appropriate

---

# 19. Persistent Storage

The monitoring services should use Docker volumes.

Example:

```text
volumes:

prometheus_data
grafana_data
loki_data
postgres_data
```

This prevents monitoring data from disappearing when containers are restarted.

---

# 20. Network Architecture

All services communicate through a Docker network.

```text
                  devops-network
                       |
       +---------------+----------------+
       |               |                |
       v               v                v
    FastAPI        Prometheus          Loki
       |               |                |
       v               +-------+--------+
   PostgreSQL                  |
                               v
                            Grafana
```

The services should communicate using service names rather than hardcoded IP addresses.

Example:

```text
http://api:8000
http://prometheus:9090
http://loki:3100
http://grafana:3000
```

---

# 21. CI/CD Architecture

The CI/CD pipeline is one of the main DevOps components of the project.

```text
Developer
    |
    | git push
    v
Git Repository
    |
    v
CI/CD Pipeline
    |
    +----> Install dependencies
    |
    +----> Run unit tests
    |
    +----> Run integration tests
    |
    +----> Build Docker image
    |
    +----> Validate configuration
    |
    +----> Deploy
    |
    v
Running Environment
```

The pipeline platform can be:

- GitHub Actions
- GitLab CI/CD
- or another CI/CD system selected for the project

---

# 22. CI Pipeline

The CI stage should verify that a change does not break the application.

Example stages:

```text
1. Checkout
2. Setup Python
3. Install dependencies
4. Lint
5. Unit tests
6. Integration tests
7. Build Docker image
```

Example:

```text
git push
    |
    v
checkout
    |
    v
pytest
    |
    v
lint
    |
    v
docker build
    |
    v
success
```

---

# 23. CD Pipeline

After successful CI:

```text
CI Success
    |
    v
Deploy
    |
    v
Docker Compose
    |
    v
Restart/update services
    |
    v
Health Check
```

The deployment should verify:

```text
API is reachable
Prometheus is running
Grafana is running
Loki is running
Database is running
```

---

# 24. Health Checks

The FastAPI application should provide:

```text
GET /health
```

Example response:

```json
{
  "status": "healthy"
}
```

Docker Compose can also use health checks.

Example:

```text
FastAPI
   |
   v
/health
   |
   +---- healthy ----> continue
   |
   +---- unhealthy --> restart / report failure
```

---

# 25. Testing Strategy

The project should include several levels of testing.

## Unit Tests

Test individual application functions.

Examples:

```text
create_order()
assign_machine()
complete_production()
simulate_failure()
```

## API Tests

Test endpoints:

```text
GET /health
GET /orders
POST /orders
GET /machines
```

## Integration Tests

Verify:

```text
FastAPI <-> PostgreSQL
```

## Load Simulation

Generate increasing traffic:

```text
10 requests/sec
50 requests/sec
100 requests/sec
500 requests/sec
```

Observe the impact through Prometheus and Grafana.

---

# 26. Incident Scenarios

The project should deliberately create incidents so that the observability system can be demonstrated.

## Incident 1 — High Traffic

```text
Normal traffic
      |
      v
Traffic increases
      |
      v
Requests/sec increases
      |
      v
Latency increases
      |
      v
Error rate increases
```

Grafana should make the incident visible.

---

## Incident 2 — Database Failure

```text
Database becomes unavailable
          |
          v
FastAPI database operations fail
          |
          +----> Prometheus: errors increase
          |
          +----> Loki: database errors appear
          |
          v
Grafana shows incident
```

---

## Incident 3 — Machine Failures

```text
Several virtual machines fail
          |
          v
offline_machines increases
          |
          v
production_failures increases
          |
          v
logs show machine failures
```

---

## Incident 4 — High API Latency

The simulator intentionally introduces delays.

Example:

```text
Normal latency: 50 ms

Incident:
500 ms
1000 ms
2000 ms
```

Prometheus detects the increase.

Loki contains the associated application logs.

---

# 27. Alerting

Grafana alerts can be configured for conditions such as:

```text
HTTP error rate > 5%

API latency > 500 ms

offline machines > 10

database errors > 5/minute
```

Example:

```text
Metric
  |
  v
Condition
  |
  +---- false ---> normal
  |
  +---- true ----> Alert
```

The exact notification channel can remain simple for the university project.

---

# 28. Suggested Grafana Dashboards

## Dashboard 1 — Application Overview

Panels:

```text
Request Rate
Error Rate
Latency
Active Machines
Productions
Failed Production Runs
```

## Dashboard 2 — Infrastructure

Panels:

```text
Container CPU
Container Memory
Container Restarts
Service Availability
```

## Dashboard 3 — Logs

Panels:

```text
INFO logs
WARNING logs
ERROR logs
Database errors
Machine failures
```

## Dashboard 4 — Incident Monitoring

Panels:

```text
Traffic
Latency
Errors
Failures
Logs
```

---

# 29. Repository Structure

Recommended structure:

```text
smart-factory-devops/
│
├── app/
│   ├── main.py
│   ├── api/
│   ├── models/
│   ├── services/
│   ├── simulation/
│   ├── metrics/
│   └── logging/
│
├── tests/
│   ├── unit/
│   ├── api/
│   └── integration/
│
├── monitoring/
│   ├── prometheus/
│   │   └── prometheus.yml
│   │
│   ├── grafana/
│   │   ├── dashboards/
│   │   └── provisioning/
│   │
│   └── loki/
│       └── loki-config.yml
│
├── docker/
│   └── Dockerfile
│
├── compose.yml
│
├── requirements.txt
│
├── .gitignore
│
├── README.md
│
└── .github/
    └── workflows/
        └── ci.yml
```

If GitLab CI is selected instead:

```text
.gitlab-ci.yml
```

can replace the GitHub Actions workflow.

---

# 30. Technology Stack

## Application

```text
Python
FastAPI
PostgreSQL
Pytest
```

## DevOps

```text
Git
Docker
Docker Compose
CI/CD
Linux
```

## Observability

```text
Prometheus
Grafana
Loki
Log Collector
```

---

# 31. Project Workflow

The complete workflow is:

```text
                  DEVELOPMENT
                       |
                       v
                     Git
                       |
                       v
                    CI/CD
                       |
              +--------+--------+
              |                 |
             Tests          Docker Build
              |                 |
              +--------+--------+
                       |
                       v
                    Deploy
                       |
                       v
                Docker Compose
                       |
          +------------+------------+
          |            |            |
          v            v            v
       FastAPI     PostgreSQL    Monitoring
          |                         |
          |                         |
     +----+----+              +-----+------+
     |         |              |            |
     v         v              v            v
  Metrics    Logs        Prometheus      Loki
     |         |              |            |
     |         +--------------+------------+
     |                        |
     +------------------------+
                              |
                              v
                           Grafana
                              |
                              v
                       Visualization
                              |
                              v
                         Detection
                              |
                              v
                       Incident Analysis
```

---

# 32. Main DevOps Concepts Demonstrated

The project should demonstrate:

## Version Control

```text
Git
branches
commits
pull requests
```

## Containerization

```text
Docker
Docker Compose
images
containers
volumes
networks
```

## Continuous Integration

```text
automated tests
linting
build verification
```

## Continuous Deployment

```text
automated deployment
health checks
service restart
```

## Monitoring

```text
Prometheus
metrics
PromQL
```

## Visualization

```text
Grafana
dashboards
queries
alerts
```

## Logging

```text
Loki
structured logs
LogQL
log analysis
```

## Troubleshooting

```text
metrics
    +
logs
    +
application behavior
    =
incident diagnosis
```

---

# 33. What Should NOT Be Overdeveloped

To keep the project small, avoid spending too much time on:

- complex frontend
- authentication
- payment systems
- real industrial protocols (OPC UA, Modbus)
- real sensors or PLC/SCADA integration
- real machine hardware
- mobile application
- machine learning
- complicated microservices
- advanced business logic

The application exists primarily to generate meaningful DevOps data.

The **DevOps infrastructure is the main project**.

---

# 34. Recommended Implementation Order

## Phase 1 — Application

Build:

```text
FastAPI
PostgreSQL
Orders
Machines
Productions
Simulation
```

---

## Phase 2 — Git

Create repository.

Add:

```text
README
.gitignore
branch strategy
commits
```

---

## Phase 3 — Docker

Create:

```text
Dockerfile
compose.yml
```

Run:

```text
FastAPI
PostgreSQL
```

---

## Phase 4 — Testing

Implement:

```text
unit tests
API tests
integration tests
```

---

## Phase 5 — Prometheus

Add:

```text
/metrics
```

Configure Prometheus.

Verify that metrics are collected.

---

## Phase 6 — Grafana

Connect Prometheus.

Create:

```text
Application Dashboard
Infrastructure Dashboard
```

---

## Phase 7 — Loki

Add structured application logging.

Deploy Loki and the log collector.

Connect Loki to Grafana.

---

## Phase 8 — Incident Simulation

Implement:

```text
normal
high traffic
database failure
machine failure
high latency
```

---

## Phase 9 — CI/CD

Automate:

```text
test
build
deploy
health check
```

---

## Phase 10 — Final Demonstration

Demonstrate:

```text
1. Normal system
2. Generate traffic
3. Grafana detects increased traffic
4. Introduce failure
5. Error rate increases
6. Investigate Loki
7. Identify root cause
8. Recover system
9. Grafana returns to normal
```

---

# 35. Final Architecture

The final project should look like:

```text
                         ┌──────────────────────┐
                         │      Developer       │
                         └──────────┬───────────┘
                                    │
                                 git push
                                    │
                                    v
                         ┌──────────────────────┐
                         │    Git Repository    │
                         └──────────┬───────────┘
                                    │
                                    v
                         ┌──────────────────────┐
                         │      CI / CD         │
                         │                      │
                         │ Tests                │
                         │ Build                │
                         │ Deploy               │
                         └──────────┬───────────┘
                                    │
                                    v
                   ┌──────────────────────────────────┐
                   │          Docker Compose          │
                   │                                  │
                   │  ┌────────────┐                  │
                   │  │  FastAPI   │                  │
                   │  │ Application │                  │
                   │  └─────┬──────┘                  │
                   │        │                         │
                   │        v                         │
                   │  ┌────────────┐                  │
                   │  │ PostgreSQL │                  │
                   │  └────────────┘                  │
                   │                                  │
                   │        │                         │
                   │        ├──── Metrics ───────┐    │
                   │        │                    │    │
                   │        └──── Logs ──────┐   │    │
                   │                         │   │    │
                   │  ┌──────────────┐       │   │    │
                   │  │  Prometheus  │◄──────┘   │    │
                   │  └──────┬───────┘           │    │
                   │         │                   │    │
                   │  ┌──────▼───────┐     ┌────▼───┐│
                   │  │    Grafana   │◄────│  Loki  ││
                   │  └──────────────┘     └────────┘│
                   │                                  │
                   └──────────────────────────────────┘
                                    │
                                    v
                         ┌──────────────────────┐
                         │ Observability        │
                         │                      │
                         │ Metrics              │
                         │ Logs                 │
                         │ Dashboards            │
                         │ Alerts                │
                         │ Incident Analysis     │
                         └──────────────────────┘
```

---

# 36. Final Project Definition

## Project Name

**Smart Factory Platform — DevOps & Observability**

## Short Description

A containerized FastAPI application simulating a smart factory, designed specifically to demonstrate modern DevOps and observability practices without requiring physical hardware.

The project uses Docker and CI/CD to ship the application, Prometheus for metrics collection, Grafana for visualization and alerting, and Loki for centralized log management and analysis.

The application intentionally generates normal traffic and simulated incidents such as high traffic, high latency, database failures, and machine failures. These events allow the monitoring stack to demonstrate detection, visualization, investigation, and recovery of application incidents.

## Main Technologies

```text
Python
FastAPI
PostgreSQL
Git
Docker
Docker Compose
CI/CD
Prometheus
Grafana
Loki
```

## Main Focus

> **The application is intentionally simple. The main focus of the project is DevOps, observability, monitoring, logging, automation, testing, deployment, and incident analysis.**


---

# 37. Documentation Requirement

## 37.1 Documentation Is Part of the Project

The implementation must include a dedicated `documentation/` folder.

The documentation is not optional and should be created **during development**, not only at the end.

The objective is that another developer should be able to clone the repository, read the documentation, understand the complete architecture, install the project, run it, test it, reproduce the demonstrations, and understand what was implemented and why.

The documentation must explain both:

1. **How to use the system**
2. **How and why the system was built**

Every major implementation step should be documented.

---

# 38. Documentation Folder

The repository should contain:

```text
documentation/
│
├── 01-project-overview.md
├── 02-architecture.md
├── 03-development-flow.md
├── 04-data-flow.md
├── 05-application.md
├── 06-docker.md
├── 07-prometheus.md
├── 08-grafana.md
├── 09-loki.md
├── 10-cicd.md
├── 11-testing.md
├── 12-simulation.md
├── 13-incident-scenarios.md
├── 14-installation.md
├── 15-configuration.md
├── 16-troubleshooting.md
├── 17-commands-reference.md
└── 18-implementation-log.md
```

A `documentation/README.md` can also be added as an index if useful.

---

# 39. Documentation Index

Create:

```text
documentation/README.md
```

It should explain the purpose of every documentation file and provide links to them.

Example structure:

```text
# Documentation

1. Project Overview
2. Architecture
3. Development Flow
4. Data Flow
5. Application
6. Docker
7. Prometheus
8. Grafana
9. Loki
10. CI/CD
11. Testing
12. Simulation
13. Incident Scenarios
14. Installation
15. Configuration
16. Troubleshooting
17. Commands Reference
18. Implementation Log
```

---

# 40. Project Overview Documentation

File:

```text
documentation/01-project-overview.md
```

Document:

- project objective
- problem being solved
- project scope
- what is intentionally not included
- main technologies
- role of each technology
- final expected result
- how the project demonstrates DevOps concepts

Clearly explain that the FastAPI application is intentionally simple and that the main focus is the DevOps/observability infrastructure.

---

# 41. Architecture Documentation

File:

```text
documentation/02-architecture.md
```

Document the complete architecture.

Include:

- all components
- purpose of every component
- communication between components
- ports
- Docker services
- networks
- volumes
- dependencies
- monitoring architecture
- logging architecture
- CI/CD architecture

Include architecture diagrams using Mermaid where appropriate.

Example:

```mermaid
flowchart TD
    Developer --> Git
    Git --> CI
    CI --> Docker
    Docker --> Compose
    Compose --> FastAPI
    FastAPI --> PostgreSQL
    FastAPI --> Prometheus
    FastAPI --> Loki
    Prometheus --> Grafana
    Loki --> Grafana
```

The diagram should always match the actual implementation.

---

# 42. Development Flow Documentation

File:

```text
documentation/03-development-flow.md
```

Document the complete developer workflow.

Explain what a developer does from the beginning to the end.

Example:

```text
Create feature
      ↓
Create branch
      ↓
Write code
      ↓
Run application locally
      ↓
Run tests
      ↓
Check metrics
      ↓
Check logs
      ↓
Commit
      ↓
Push
      ↓
CI pipeline
      ↓
Build
      ↓
Deploy
      ↓
Verify
```

Explain each step.

Include the actual commands used.

For example:

```bash
git checkout -b feature/example
git add .
git commit -m "Add example feature"
git push origin feature/example
```

The documentation must explain **why each step exists**, not only list commands.

---

# 43. Data Flow Documentation

File:

```text
documentation/04-data-flow.md
```

Document how data moves through the entire system.

This must include at least:

## Business Data

```text
Simulation
    ↓
FastAPI
    ↓
PostgreSQL
```

Explain:

- how simulated orders are generated
- how machines are generated
- how production events are generated
- how data is sent to the API
- how the API processes it
- how data is stored

## Metrics Data

```text
FastAPI
    ↓
/metrics
    ↓
Prometheus
    ↓
Grafana
```

Explain:

- what metrics are generated
- how Prometheus collects them
- how PromQL is used
- how Grafana queries them

## Log Data

```text
FastAPI
    ↓
Application Logs
    ↓
Log Collector
    ↓
Loki
    ↓
Grafana
```

Explain:

- where logs are generated
- how they are collected
- how Loki stores them
- how LogQL is used
- how Grafana displays them

## Incident Data Flow

Document what happens when an incident occurs.

Example:

```text
Database failure
      ↓
FastAPI errors
      ↓
Error metrics increase
      ↓
Error logs generated
      ↓
Prometheus detects metric change
      ↓
Loki stores logs
      ↓
Grafana displays both
      ↓
Developer investigates
```

---

# 44. Application Documentation

File:

```text
documentation/05-application.md
```

Document the FastAPI application.

Include:

- project structure
- endpoints
- models
- services
- database interaction
- simulation engine
- metrics implementation
- logging implementation
- health checks
- configuration
- error handling

For every important endpoint, document:

```text
Method
Path
Purpose
Request
Response
Possible errors
Example
```

Example:

```text
GET /health

Purpose:
Check whether the API is running.

Response:
{
    "status": "healthy"
}
```

---

# 45. Docker Documentation

File:

```text
documentation/06-docker.md
```

Document:

- Dockerfile
- Docker image
- Docker Compose
- services
- networks
- volumes
- environment variables
- exposed ports
- service dependencies
- health checks
- container lifecycle

Explain:

```text
docker compose up
docker compose up -d
docker compose down
docker compose ps
docker compose logs
docker compose restart
```

Explain what each command does.

Also document why Docker is used in this project.

---

# 46. Prometheus Documentation

File:

```text
documentation/07-prometheus.md
```

Document:

- what Prometheus does
- why it is used
- metrics exposed by FastAPI
- `/metrics`
- scrape configuration
- Prometheus configuration
- PromQL queries
- important metrics
- how to verify Prometheus is working

For every important metric, document:

```text
Metric name
Meaning
Type
Labels
Where it is generated
How it is used in Grafana
```

Include practical PromQL examples.

---

# 47. Grafana Documentation

File:

```text
documentation/08-grafana.md
```

Document:

- Grafana installation/configuration
- data sources
- Prometheus data source
- Loki data source
- dashboards
- dashboard panels
- queries
- variables
- alerts
- how to import/provision dashboards

For every dashboard, document:

```text
Dashboard name
Purpose
Panels
Data source
Query used
What the panel tells the developer
```

Include screenshots if useful.

---

# 48. Loki Documentation

File:

```text
documentation/09-loki.md
```

Document:

- what Loki does
- why it is used
- log architecture
- log collector
- Loki configuration
- labels
- LogQL
- important queries
- how to search errors
- how to correlate logs with metrics

Include practical examples such as:

```text
Find all ERROR logs
Find database errors
Find machine failures
Find logs for a specific service
Find logs during an incident
```

---

# 49. CI/CD Documentation

File:

```text
documentation/10-cicd.md
```

Document the complete pipeline.

Explain:

```text
Git push
   ↓
Pipeline starts
   ↓
Checkout
   ↓
Install dependencies
   ↓
Lint
   ↓
Tests
   ↓
Build Docker image
   ↓
Deploy
   ↓
Health check
```

For each stage explain:

- what happens
- why it exists
- command used
- expected result
- what happens if it fails

The documentation must match the actual CI/CD implementation.

---

# 50. Testing Documentation

File:

```text
documentation/11-testing.md
```

Document all testing levels.

Include:

## Unit Testing

What is tested and how to run it.

## API Testing

What endpoints are tested.

## Integration Testing

How FastAPI and PostgreSQL are tested together.

## Container Testing

How the containerized application is verified.

## Monitoring Testing

How to verify:

```text
Prometheus receives metrics
Grafana displays metrics
Loki receives logs
Grafana displays logs
```

## CI Testing

Explain how the same tests are executed automatically by CI/CD.

For every test, document:

```text
Purpose
Command
Expected result
Failure example
```

---

# 51. Simulation Documentation

File:

```text
documentation/12-simulation.md
```

Explain how the simulated environment works.

Document:

- machine generation
- order generation
- production generation
- traffic generation
- random events
- failure generation
- simulation modes
- configuration values
- how to start/stop the simulation

Document all simulation endpoints or commands.

Example:

```text
POST /simulation/high-traffic
```

Explain exactly what changes when this mode is activated.

---

# 52. Incident Scenario Documentation

File:

```text
documentation/13-incident-scenarios.md
```

Create a step-by-step runbook for every incident.

At minimum:

1. High traffic
2. Database failure
3. Machine failure
4. High latency
5. Recovery

For each incident document:

```text
1. How to trigger it
2. Expected metric changes
3. Expected log messages
4. What Grafana should show
5. How to investigate
6. How to identify the root cause
7. How to recover
8. How to verify recovery
```

Example:

```text
Database Failure

Trigger:
POST /simulation/database-failure

Expected:
- database errors increase
- HTTP 500 responses increase
- latency may increase
- Loki receives database error logs

Investigation:
1. Open Grafana
2. Check error-rate panel
3. Open Loki logs
4. Search database errors
5. Identify database failure
6. Restore database
7. Verify metrics return to normal
```

---

# 53. Installation Documentation

File:

```text
documentation/14-installation.md
```

This must be a complete **from-zero installation guide**.

Assume the reader has never installed the project before.

Document:

## Prerequisites

- operating system requirements
- Git
- Docker
- Docker Compose
- Python if required locally
- required ports
- required resources

## Clone Repository

```bash
git clone <repository>
cd <project>
```

## Configuration

Explain environment variables and configuration files.

## Start Project

```bash
docker compose up -d
```

## Verify Services

```bash
docker compose ps
```

## Verify API

```bash
curl http://localhost:<port>/health
```

## Verify Prometheus

Explain how to access and verify Prometheus.

## Verify Grafana

Explain how to access Grafana and configure/verify data sources.

## Verify Loki

Explain how to verify logs.

The installation guide must be sufficient for a new developer to reproduce the complete environment.

---

# 54. Configuration Documentation

File:

```text
documentation/15-configuration.md
```

Document every configuration file.

For each configuration file explain:

```text
File
Purpose
Important settings
Dependencies
What happens if it is changed
```

Include:

```text
.env
compose.yml
Dockerfile
prometheus.yml
Loki configuration
Grafana provisioning
CI/CD configuration
```

Do not expose real secrets.

Use placeholders for sensitive values.

---

# 55. Troubleshooting Documentation

File:

```text
documentation/16-troubleshooting.md
```

Document common problems and solutions.

Examples:

```text
Container does not start
Port already in use
FastAPI cannot connect to PostgreSQL
Prometheus cannot scrape API
Grafana cannot connect to Prometheus
Grafana cannot connect to Loki
Logs are not appearing
Metrics are missing
CI pipeline fails
Docker image fails to build
Health check fails
```

For every issue use:

```text
Problem
Possible cause
How to diagnose
Solution
Verification
```

---

# 56. Commands Reference

File:

```text
documentation/17-commands-reference.md
```

Create a quick reference for all important commands.

Include:

## Git

```bash
git status
git add .
git commit
git push
git pull
```

## Docker

```bash
docker build
docker images
docker ps
docker logs
docker exec
```

## Docker Compose

```bash
docker compose up
docker compose down
docker compose ps
docker compose logs
docker compose restart
```

## Testing

```bash
pytest
```

## API

Examples using:

```bash
curl
```

## Prometheus

Useful PromQL queries.

## Loki

Useful LogQL queries.

The commands must reflect the actual implementation.

---

# 57. Implementation Log

File:

```text
documentation/18-implementation-log.md
```

This file is particularly important.

The developer/agent must document **what was actually done during development**.

Do not write a generic theoretical explanation.

Record actual implementation decisions.

Example:

```text
# Implementation Log

## Step 1 — FastAPI Setup

Implemented:
- Created FastAPI project
- Added health endpoint
- Added PostgreSQL connection

Files changed:
- app/main.py
- app/database.py

Verification:
- API started successfully
- /health returned 200

## Step 2 — Docker

Implemented:
- Added Dockerfile
- Added compose.yml
- Added PostgreSQL service

Verification:
- Containers started successfully

## Step 3 — Prometheus

Implemented:
- Added /metrics
- Added Prometheus service
- Configured scraping

Verification:
- Metrics visible in Prometheus

...
```

Continue this for every major implementation step.

---

# 58. Documentation Rules for the Agent

While implementing the project, the agent must follow these rules:

### Rule 1 — Document Every Major Feature

Whenever a major component is implemented, update the corresponding documentation.

### Rule 2 — Document Actual Implementation

Documentation must describe what was actually implemented, not what was originally planned if the implementation changed.

### Rule 3 — Keep Documentation Synchronized

If the architecture, commands, configuration, ports, file structure, or behavior changes, update the documentation.

### Rule 4 — Include Commands

Whenever a process requires a command, document the exact command that works with the current project.

### Rule 5 — Explain Why

Do not only write:

```text
docker compose up -d
```

Explain why the command is used and what it starts.

### Rule 6 — Document Verification

After implementing a component, document how it was verified.

Example:

```text
Implementation:
Prometheus configured.

Verification:
Prometheus target status is UP.
```

### Rule 7 — Document Failures

If an implementation caused a problem and it was fixed, document the problem and solution in the implementation log or troubleshooting guide.

### Rule 8 — Use Real Project Values

Use the actual:

- ports
- service names
- container names
- file paths
- commands
- endpoints
- metric names
- log labels
- configuration values

Do not invent documentation values that do not match the project.

### Rule 9 — Keep Documentation Reproducible

A new developer should be able to follow the documentation from a clean machine and reproduce the project.

### Rule 10 — Update Documentation Before Finishing

Before considering the project complete, verify that the documentation describes the final implementation.

---

# 59. Definition of Done for Documentation

The project is not considered complete until:

```text
[ ] documentation/ exists

[ ] Project overview documented

[ ] Architecture documented

[ ] Development flow documented

[ ] Data flow documented

[ ] Application documented

[ ] Docker documented

[ ] Prometheus documented

[ ] Grafana documented

[ ] Loki documented

[ ] CI/CD documented

[ ] Testing documented

[ ] Simulation documented

[ ] Incident scenarios documented

[ ] Installation documented

[ ] Configuration documented

[ ] Troubleshooting documented

[ ] Commands documented

[ ] Implementation log completed

[ ] Architecture diagrams match implementation

[ ] Commands have been verified

[ ] Installation guide has been tested

[ ] Monitoring has been verified

[ ] Logging has been verified

[ ] Incident scenarios have been tested
```

---

# 60. Final Documentation Goal

The final repository should allow a developer to answer all of these questions without asking the original developer:

```text
What is this project?
        ↓
How is it structured?
        ↓
How do I install it?
        ↓
How do I start it?
        ↓
How does data move through it?
        ↓
How does the developer workflow work?
        ↓
How does CI/CD work?
        ↓
How are metrics collected?
        ↓
How are logs collected?
        ↓
How does Grafana visualize them?
        ↓
How do I test the system?
        ↓
How do I simulate an incident?
        ↓
How do I diagnose the incident?
        ↓
How do I recover the system?
        ↓
What exactly was implemented?
```

The documentation should function as a **complete technical guide, installation manual, developer guide, operations guide, troubleshooting guide, and implementation record** for the project.
