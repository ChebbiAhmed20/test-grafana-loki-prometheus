"""API endpoint tests for Smart Factory using FastAPI TestClient."""


def test_health_endpoint(client) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"
    assert data["database"] == "connected"
    assert data["simulation_mode"] == "normal"


def test_machines_endpoints(client) -> None:
    resp = client.get("/machines")
    assert resp.status_code == 200
    machines = resp.json()
    assert len(machines) >= 10

    first_id = machines[0]["machine_id"]
    detail = client.get(f"/machines/{first_id}")
    assert detail.status_code == 200
    assert detail.json()["machine_id"] == first_id

    missing = client.get("/machines/M999")
    assert missing.status_code == 404


def test_jobs_and_production_flow(client) -> None:
    create_resp = client.post("/jobs", json={"product_code": "PROD-API-1"})
    assert create_resp.status_code == 201
    job = create_resp.json()
    assert job["product_code"] == "PROD-API-1"
    assert job["status"] == "ASSIGNED"

    list_resp = client.get("/jobs")
    assert list_resp.status_code == 200
    assert any(j["job_id"] == job["job_id"] for j in list_resp.json())

    get_resp = client.get(f"/jobs/{job['job_id']}")
    assert get_resp.status_code == 200

    prod_resp = client.post(
        "/production", json={"job_id": job["job_id"], "passed": True}
    )
    assert prod_resp.status_code == 200
    assert prod_resp.json()["status"] == "COMPLETED"


def test_metrics_endpoint_exposes_prometheus_metrics(client) -> None:
    client.get("/health")
    resp = client.get("/metrics")
    assert resp.status_code == 200
    body = resp.text
    assert "http_requests_total" in body
    assert "active_machines" in body
    assert "database_operations_total" in body


def test_simulation_mode_endpoints_and_database_failure(client) -> None:
    assert client.post("/simulation/high-load").status_code == 200
    assert client.get("/simulation/status").json()["mode"] == "high_load"

    assert client.post("/simulation/machine-failure").status_code == 200
    assert client.get("/simulation/status").json()["machine_failure_active"] is True

    assert client.post("/simulation/database-failure").status_code == 200
    err_resp = client.post("/jobs", json={"product_code": "PROD-FAIL"})
    assert err_resp.status_code == 500

    reset_resp = client.post("/simulation/reset")
    assert reset_resp.status_code == 200
    assert reset_resp.json()["mode"] == "normal"

    ok_resp = client.post("/jobs", json={"product_code": "PROD-RECOVERED"})
    assert ok_resp.status_code == 201
