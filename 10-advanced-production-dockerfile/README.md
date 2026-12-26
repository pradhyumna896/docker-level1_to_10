# Lesson 10: Advanced Production-Ready Dockerfile

## 1. What We Are Learning

In this final lesson, you will bring together every concept from Lessons 01–09 into a realistic, production-ready `Dockerfile`. You will learn:

- How to combine **multi-stage builds** with **layer caching** for fast, small images.
- How `.dockerignore` prevents secrets and junk files from entering the build context.
- Why production Python apps use a WSGI server (`gunicorn`) instead of Flask's built-in development server.
- How to run a **zero-extra-tool** `HEALTHCHECK` using Python's standard library.
- How to harden security with a **non-root user** and minimal runtime image.

---

## 2. Prerequisites

- Completion of Lessons 01 through 09.
- Docker installed and running.

---

## 3. Complete Dockerfile

```dockerfile
# Stage 1: Build dependencies in an isolated virtual environment
FROM python:3.12-alpine AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /build

RUN apk add --no-cache gcc musl-dev

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt


# Stage 2: Minimal, non-root production runtime image
FROM python:3.12-alpine AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production \
    PORT=8000 \
    PATH="/opt/venv/bin:$PATH"

RUN addgroup -S appgroup && adduser -S appuser -G appgroup

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
COPY --chown=appuser:appgroup app.py .

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app:app"]
```

---

## 4. Line-by-Line Explanation

### Stage 1: Builder

**LINE 2:**
```dockerfile
FROM python:3.12-alpine AS builder
```
- Starts Stage 1 from `python:3.12-alpine` and names it `builder`.

**LINES 4–5:**
```dockerfile
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
```
- `PYTHONDONTWRITEBYTECODE=1` stops Python from writing `.pyc` files to disk inside the container.
- `PYTHONUNBUFFERED=1` forces Python logs (`print`, `gunicorn` logs) to appear immediately in `docker logs` instead of being buffered.

**LINE 7:**
```dockerfile
WORKDIR /build
```
- Sets `/build` as the working directory for Stage 1.

**LINE 9:**
```dockerfile
RUN apk add --no-cache gcc musl-dev
```
- Installs C build tools needed if any dependency in `requirements.txt` compiles C extensions. These tools stay in `builder` and never reach the final image.

**LINES 11–12:**
```dockerfile
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
```
- Creates an isolated virtual environment at `/opt/venv` and adds its `bin` folder to `PATH` so `pip` and `python` automatically use it.

**LINE 14:**
```dockerfile
COPY requirements.txt .
```
- Copies **only** `requirements.txt` first. Because `app.py` is not copied here, editing `app.py` will **not** invalidate the `pip install` cache!

**LINES 15–16:**
```dockerfile
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt
```
- Upgrades `pip` and installs `flask` and `gunicorn` into `/opt/venv` without storing pip's download cache.

### Stage 2: Runtime

**LINE 20:**
```dockerfile
FROM python:3.12-alpine AS runtime
```
- Starts a fresh, clean image for production—no `gcc`, no `musl-dev`, no `/build` leftovers.

**LINES 22–26:**
```dockerfile
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production \
    PORT=8000 \
    PATH="/opt/venv/bin:$PATH"
```
- Sets Python runtime flags, default `APP_ENV=production`, `PORT=8000`, and activates `/opt/venv` on `PATH`—all in a single `ENV` instruction (one metadata step).

**LINE 28:**
```dockerfile
RUN addgroup -S appgroup && adduser -S appuser -G appgroup
```
- Creates a dedicated non-root group (`appgroup`) and user (`appuser`).

**LINE 30:**
```dockerfile
WORKDIR /app
```
- Sets `/app` as the runtime working directory.

**LINE 32:**
```dockerfile
COPY --from=builder /opt/venv /opt/venv
```
- Copies the pre-built virtual environment (with Flask and Gunicorn) from Stage 1 into Stage 2.

**LINE 33:**
```dockerfile
COPY --chown=appuser:appgroup app.py .
```
- Copies `app.py` from your local folder (filtered by `.dockerignore`) into `/app/app.py`, owned by `appuser:appgroup`.

**LINE 35:**
```dockerfile
USER appuser
```
- Switches from `root` to `appuser` so the web server runs with minimal privileges.

**LINE 37:**
```dockerfile
EXPOSE 8000
```
- Documents that the container listens on port `8000`.

**LINES 39–40:**
```dockerfile
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1
```
- Checks `/health` every 15 seconds using Python's built-in `urllib.request`.
- **Why Python instead of `curl`?** We did not have to install `curl` in the production image, keeping the image smaller and reducing the number of installed binaries.

**LINE 42:**
```dockerfile
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app:app"]
```
- Starts **Gunicorn**, a production-grade WSGI HTTP server, binding to `0.0.0.0:8000` with 2 worker processes serving the `app` object from `app.py`.

---

## 5. Explanation of Every New Concept & File

| Feature | Purpose |
| :--- | :--- |
| `.dockerignore` | Excludes files/folders (like `.git/`, `.env`, `__pycache__/`, `README.md`) from the build context before `docker build` sends files to the daemon. |
| `gunicorn` | A production WSGI server that handles concurrent requests safely, unlike Flask's built-in development server. |
| `PYTHONDONTWRITEBYTECODE=1` | Prevents `.pyc` bytecode cache files from cluttering the container. |
| `PYTHONUNBUFFERED=1` | Ensures logs stream to `docker logs` in real time. |

---

## 6. Folder Structure

```text
10-advanced-production-dockerfile/
├── .dockerignore
├── Dockerfile
├── README.md
├── app.py
└── requirements.txt
```

---

## 7. Step-by-Step Execution

Navigate into the lesson directory:

```bash
cd 10-advanced-production-dockerfile
```

---

## 8. Docker Build Command

```bash
docker build -t prod-flask-app:1.0.0 .
```

---

## 9. Docker Run Command

Run the container in detached mode on port `8000`:

```bash
docker run -d --name prod-app -p 8000:8000 prod-flask-app:1.0.0
```

Test both endpoints:

```bash
curl http://localhost:8000/
curl http://localhost:8000/health
```

Check health status and logs:

```bash
docker ps
docker logs prod-app
```

Clean up when done:

```bash
docker stop prod-app
docker rm prod-app
```

---

## 10. Expected Output

`curl http://localhost:8000/` returns:

```json
{"environment":"production","service":"docker-from-zero-to-advanced","status":"running"}
```

`curl http://localhost:8000/health` returns:

```json
{"status":"healthy"}
```

`docker ps` shows `(healthy)` after ~15 seconds, and `docker logs prod-app` shows Gunicorn starting 2 workers on `http://0.0.0.0:8000`.

---

## 11. How Docker Executes the Instructions Internally

1. **Context filtering (`.dockerignore`):** Before sending files to the Docker daemon, the CLI skips everything listed in `.dockerignore`, making the build faster and preventing accidental `.env` secret leaks.
2. **Layer caching (`requirements.txt`):** Docker builds `/opt/venv` once and caches it. Future code-only edits to `app.py` skip `pip install` and rebuild in seconds.
3. **Minimal runtime (`Stage 2`):** Only `/opt/venv` and `app.py` exist in the final image, running under `appuser` with Gunicorn managing worker processes.

---

## 12. Common Errors and Troubleshooting

| Error | Cause | Solution |
| :--- | :--- | :--- |
| `gunicorn: not found` | `PATH="/opt/venv/bin:$PATH"` missing in Stage 2. | Ensure `PATH` includes `/opt/venv/bin` in Stage 2. |
| `.env` or large folders slow down `docker build` | Missing `.dockerignore` or wrong pattern. | Verify `.dockerignore` is in the same folder as the build context (`.`). |
| Healthcheck fails with `ConnectionRefusedError` | Gunicorn bound to `127.0.0.1` or different port than `8000`. | Ensure `--bind 0.0.0.0:8000` matches `http://127.0.0.1:8000/health`. |

---

## 13. Practical Exercise

1. Override `APP_ENV` at runtime without rebuilding:
   ```bash
   docker run -d --name prod-staging -p 8001:8000 -e APP_ENV=staging prod-flask-app:1.0.0
   curl http://localhost:8001/
   ```
   Verify `"environment": "staging"` is returned!
2. Clean up: `docker stop prod-staging && docker rm prod-staging`.
3. Create a dummy `.env` file in `10-advanced-production-dockerfile/`, rebuild, and verify it is **not** inside the container (`docker run --rm prod-flask-app:1.0.0 ls -la`) thanks to `.dockerignore`. Remove the dummy `.env` file afterward.

---

## 14. What We Learned

- Production Dockerfiles combine **multi-stage builds**, **layer caching**, **`.dockerignore`**, **non-root `USER`**, **`HEALTHCHECK`**, and a **production server (`gunicorn`)**.
- Keeping build tools (`gcc`) out of the runtime stage shrinks image size and reduces security vulnerabilities.

---

## 15. Congratulations!

You have completed all 10 lessons in **Docker From Zero to Advanced**! You now know how to go from a 2-line `alpine` container to a secure, cached, health-checked, multi-stage production `Dockerfile`.

Return to the [Main Repository README](../README.md) for the Docker command cheat sheet and next steps.
