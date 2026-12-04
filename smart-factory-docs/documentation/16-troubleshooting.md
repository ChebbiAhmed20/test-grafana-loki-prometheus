# 16. Troubleshooting

## 1. Port Already in Use (e.g. `5432` or `8000`)
- **Problem:** `Bind for 0.0.0.0:5432 failed: port is already allocated`.
- **Cause:** Another PostgreSQL or service is already bound to that host port.
- **Solution:** `compose.yml` maps PostgreSQL to host port `5433` by default (`POSTGRES_HOST_PORT=5433`). Adjust `APP_PORT` or `POSTGRES_HOST_PORT` in `.env` if needed.

## 2. FastAPI Cannot Connect to PostgreSQL
- **Diagnose:** `docker compose logs database api`
- **Cause:** `DATABASE_URL` host mismatch or `database` container still initializing.
- **Solution:** Ensure `DATABASE_URL` uses `database:5432` inside Docker and `localhost:5433` from the host.

## 3. Prometheus Target Is `DOWN`
- **Diagnose:** Open `http://localhost:9090/targets`.
- **Cause:** `api` container is not running or not on `devops-network`.
- **Solution:** Check `docker compose ps` and `curl http://localhost:8000/metrics`.

## 4. Logs Are Not Appearing in Loki / Grafana
- **Diagnose:** `docker compose logs log-collector`
- **Cause:** Container missing `logging: "promtail"` label or `/var/run/docker.sock` mount issue.
- **Solution:** Verify `labels: logging: "promtail"` in `compose.yml` and restart `log-collector`.

## 5. Grafana Shows "No Data"
- **Diagnose:** Check Grafana **Connections -> Data sources** (`Prometheus` and `Loki` test buttons).
- **Cause:** Time range is too old or Prometheus/Loki URLs are unreachable.
- **Solution:** Set Grafana time range to **Last 15 minutes** and refresh.
