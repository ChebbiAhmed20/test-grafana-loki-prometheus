# 3. Development Flow

## End-to-End Developer Workflow

```text
Create feature branch
        ↓
Write code & update docs
        ↓
Run locally & check /health, /metrics
        ↓
Run ruff & pytest
        ↓
Commit & push to Git
        ↓
GitHub Actions CI runs tests, PostgreSQL check & Docker build
        ↓
Deploy with Docker Compose & verify observability stack
```

## Step-by-Step Guide

### 1. Create a Feature Branch
Keep `main` stable by developing features or fixes on short-lived branches:
```bash
git checkout -b feature/my-change
```

### 2. Develop & Test Locally
Activate the virtual environment and run the API or test suite:
```bash
.venv\Scripts\activate        # Windows PowerShell
ruff check app tests          # Lint code before running tests
pytest                        # Run unit, API, and integration tests
```
*Why:* Catching syntax, import, and logic errors locally gives sub-second feedback before pushing to CI.

### 3. Verify Containerized Build
Rebuild and start the stack to verify Docker packaging and observability integration:
```bash
docker compose up -d --build
docker compose ps
```

### 4. Commit and Push
```bash
git add .
git commit -m "Describe the change clearly"
git push origin feature/my-change
```
*Why:* Pushing triggers the `.github/workflows/ci.yml` pipeline, which runs linting, unit/API tests, a live PostgreSQL integration test, and a full Docker Compose smoke test.
