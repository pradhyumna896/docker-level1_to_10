# Lesson 09: Docker HEALTHCHECK

## 1. What We Are Learning

Just because a container is running does not mean the application inside it is actually working—it could be frozen, stuck in an infinite loop, or still starting up. In this lesson, you will learn:

- How to add a `/health` endpoint to a Flask web application.
- How to configure Docker's `HEALTHCHECK` instruction (`--interval`, `--timeout`, `--start-period`, `--retries`).
- What `starting`, `healthy`, and `unhealthy` container states mean.
- How to inspect a container's health status using `docker ps` and `docker inspect`.

---

## 2. Prerequisites

- Completion of [Lesson 08: Running Containers as Non-Root Users](../08-non-root-container/README.md).
- Docker installed and running.

---

## 3. Complete Dockerfile

```dockerfile
FROM python:3.12-alpine
RUN apk add --no-cache curl
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 5000
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5000/health || exit 1
CMD ["python", "app.py"]
```

---

## 4. Line-by-Line Explanation

**LINE 1:**
```dockerfile
FROM python:3.12-alpine
```
- **What is it?** Sets the base image to Python 3.12 on Alpine Linux.

**LINE 2:**
```dockerfile
RUN apk add --no-cache curl
```
- **What is it?** Installs `curl` inside the image.
- **Why do we need it?** Our `HEALTHCHECK` command uses `curl` to send an HTTP request to `http://localhost:5000/health`.

**LINE 3:**
```dockerfile
WORKDIR /app
```
- **What is it?** Sets `/app` as the working directory inside the container.

**LINE 4:**
```dockerfile
COPY requirements.txt .
```
- **What is it?** Copies `requirements.txt` (which lists `flask==3.1.0`) into `/app/requirements.txt` **before** copying `app.py`.
- **Why in this order?** Docker caches layers! If you edit `app.py` later without changing `requirements.txt`, Docker reuses the cached `pip install` layer instead of reinstalling Flask every time.

**LINE 5:**
```dockerfile
RUN pip install --no-cache-dir -r requirements.txt
```
- **What is it?** Installs Python dependencies listed in `requirements.txt`.
- **Why `--no-cache-dir`?** Prevents `pip` from saving download caches inside the image, keeping it smaller.

**LINE 6:**
```dockerfile
COPY app.py .
```
- **What is it?** Copies `app.py` into `/app/app.py`.

**LINE 7:**
```dockerfile
EXPOSE 5000
```
- **What is it?** Documents that Flask listens on port `5000`.

**LINES 8–9:**
```dockerfile
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5000/health || exit 1
```
- **What is it?** Tells Docker how to periodically test whether the container is actually working.
- **Options explained:**
  - `--interval=10s`: Run the check every 10 seconds.
  - `--timeout=3s`: If the check takes longer than 3 seconds, consider it failed.
  - `--start-period=5s`: Give the app 5 seconds to boot up before counting failures against it.
  - `--retries=3`: Mark the container `unhealthy` only after 3 consecutive failed checks.
  - `CMD curl -f http://localhost:5000/health || exit 1`: `curl -f` fails (non-zero exit) on HTTP errors (like 404 or 500), and `|| exit 1` ensures Docker receives exit code `1` (unhealthy) on failure or `0` (healthy) on success. (The `\` at the end of Line 8 continues the instruction onto Line 9.)

**LINE 10:**
```dockerfile
CMD ["python", "app.py"]
```
- **What is it?** Starts the Flask web server on `0.0.0.0:5000`.

---

## 5. Explanation of Every New Docker Keyword

| Keyword / Flag | Purpose |
| :--- | :--- |
| `HEALTHCHECK` | Defines a command Docker runs inside the container to test if the app is healthy. |
| `--interval` | Time between health checks (default: `30s`). |
| `--timeout` | Maximum time a single check can take before failing (default: `30s`). |
| `--start-period` | Grace period for slow-starting apps before failures count (default: `0s`). |
| `--retries` | Consecutive failures needed to become `unhealthy` (default: `3`). |

### Health States Explained

1. **`starting`:** Initial state right after the container starts, before the first successful check.
2. **`healthy`:** The `HEALTHCHECK` command returned exit code `0`.
3. **`unhealthy`:** The `HEALTHCHECK` command failed `--retries` times in a row (after `--start-period`).

---

## 6. Folder Structure

```text
09-docker-healthcheck/
├── Dockerfile
├── app.py
├── requirements.txt
└── README.md
```

---

## 7. Step-by-Step Execution

Navigate into the lesson directory:

```bash
cd 09-docker-healthcheck
```

---

## 8. Docker Build Command

```bash
docker build -t healthcheck-demo .
```

---

## 9. Docker Run Command

Run the container in detached mode (`-d`) with a name so we can watch its health status:

```bash
docker run -d --name health-app -p 5000:5000 healthcheck-demo
```

Check the container status right away, and again after 10–15 seconds:

```bash
docker ps
```

Inspect detailed health check logs:

```bash
docker inspect --format='{{json .State.Health}}' health-app
```

When finished, stop and remove the container:

```bash
docker stop health-app
docker rm health-app
```

---

## 10. Expected Output

In `docker ps`, you will initially see `(health: starting)` in the `STATUS` column, and after ~10 seconds it changes to `(healthy)`:

```text
NAMES        STATUS
health-app   Up 12 seconds (healthy)
```

Visiting `http://localhost:5000/health` returns:

```json
{"status":"healthy"}
```

---

## 11. How Docker Executes the Instructions Internally

1. **Container starts:** Docker marks the container's health as `starting`.
2. **Periodic execution:** Every `--interval` (10s), the Docker daemon runs `curl -f http://localhost:5000/health || exit 1` inside the running container (similar to `docker exec`).
3. **Exit code check:** Exit code `0` resets the failure counter and sets state to `healthy`. Non-zero exit codes increment the failure counter; reaching `3` (`--retries=3`) sets the state to `unhealthy`.

---

## 12. Common Errors and Troubleshooting

| Error | Cause | Solution |
| :--- | :--- | :--- |
| Container stuck in `unhealthy` | `curl` is not installed in the image, or the `/health` route returns 404/500. | Check `docker inspect --format='{{json .State.Health}}' health-app` to see the exact error message. |
| `HEALTHCHECK` passes even when app is broken | Forgot `-f` on `curl`. Without `-f`, `curl` exits `0` even on HTTP `500` errors! | Always use `curl -f` (fail silently with non-zero exit code on HTTP errors). |

---

## 13. Practical Exercise

1. Temporarily break the `/health` endpoint in `app.py` so it returns `500` instead of `200`:
   ```python
   return jsonify({"status": "broken"}), 500
   ```
2. Rebuild and run the container (`docker build -t healthcheck-demo .`, then `docker run -d --name health-app -p 5000:5000 healthcheck-demo`).
3. Watch `docker ps` over 30–35 seconds as the status transitions from `(health: starting)` to `(unhealthy)`.
4. Restore `200` in `app.py` and clean up with `docker stop health-app && docker rm health-app`.

---

## 14. What We Learned

- `HEALTHCHECK` lets Docker verify that your application is actually responding, not just running.
- Containers transition through `starting`, `healthy`, and `unhealthy` states.
- Copying `requirements.txt` before `app.py` speeds up rebuilds using Docker layer caching.

---

## 15. What the Next Lesson Introduces

In [Lesson 10: Advanced Production-Ready Dockerfile](../10-advanced-production-dockerfile/README.md), you will combine everything you learned—multi-stage builds, `.dockerignore`, layer caching, environment variables, non-root users, `HEALTHCHECK`, and a production WSGI server (`gunicorn`)—into a complete production-ready Dockerfile.
