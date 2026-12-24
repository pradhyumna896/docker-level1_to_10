# Lesson 08: Running Containers as Non-Root Users

## 1. What We Are Learning

By default, processes inside a Docker container run as `root` (user ID `0`). If an attacker finds a vulnerability in your application and breaks out of the container, running as `root` gives them far more power than necessary. In this lesson, you will learn:

- Why running containers as `root` is a security risk.
- How to create a dedicated non-root user and group inside an image.
- How to set proper file ownership (`--chown` and `chown`).
- How to switch to the non-root user using the `USER` instruction.

---

## 2. Prerequisites

- Completion of [Lesson 07: Multi-Stage Builds](../07-multi-stage-build/README.md).
- Docker installed and running.

---

## 3. Complete Dockerfile

```dockerfile
FROM python:3.12-alpine
RUN addgroup -S appgroup && adduser -S appuser -G appgroup
WORKDIR /app
COPY --chown=appuser:appgroup app.py .
RUN chown -R appuser:appgroup /app
USER appuser
CMD ["python", "app.py"]
```

---

## 4. Line-by-Line Explanation

**LINE 1:**
```dockerfile
FROM python:3.12-alpine
```
- **What is it?** Uses Python 3.12 on Alpine Linux as the base image.

**LINE 2:**
```dockerfile
RUN addgroup -S appgroup && adduser -S appuser -G appgroup
```
- **What is it?** Creates a system group named `appgroup` and a system user named `appuser` inside that group.
- **Why do we need it?** We want a dedicated, low-privilege user just for running our application.
- **What do the flags mean?** In Alpine Linux (`adduser`/`addgroup`), `-S` creates a lightweight system account (no password, no home directory login clutter), and `-G appgroup` assigns `appuser` to `appgroup`.

**LINE 3:**
```dockerfile
WORKDIR /app
```
- **What is it?** Sets `/app` as the working directory (and creates `/app` if it does not exist).
- **Note:** Because we have not switched users yet, `/app` is initially created and owned by `root`.

**LINE 4:**
```dockerfile
COPY --chown=appuser:appgroup app.py .
```
- **What is it?** Copies `app.py` into `/app/app.py` and immediately sets its owner to `appuser:appgroup`.
- **Why do we need `--chown`?** Without `--chown`, `COPY` creates files owned by `root`, which could prevent `appuser` from modifying or executing them.

**LINE 5:**
```dockerfile
RUN chown -R appuser:appgroup /app
```
- **What is it?** Recursively changes ownership of the `/app` directory itself to `appuser:appgroup`.
- **Why do we need it?** Our `app.py` writes a new file (`/app/output.txt`). Even if `app.py` is owned by `appuser`, `appuser` also needs write permission on the `/app` folder to create new files inside it!

**LINE 6:**
```dockerfile
USER appuser
```
- **What is it?** `USER` switches the active user for all following `RUN`, `CMD`, and `ENTRYPOINT` instructions—and for the running container.
- **Why do we need it?** Ensures our application runs with minimal privileges instead of `root`.

**LINE 7:**
```dockerfile
CMD ["python", "app.py"]
```
- **What is it?** Runs `python app.py` as `appuser`.

---

## 5. Explanation of Every New Docker Keyword

| Keyword | Purpose |
| :--- | :--- |
| `USER` | Sets the username (or UID) used to run subsequent build steps and the container's runtime process. |
| `COPY --chown=<user>:<group>` | Sets file ownership at copy time without needing an extra `RUN chown` layer for those files. |

---

## 6. Folder Structure

```text
08-non-root-container/
├── Dockerfile
├── app.py
└── README.md
```

---

## 7. Step-by-Step Execution

Navigate into the lesson directory:

```bash
cd 08-non-root-container
```

---

## 8. Docker Build Command

```bash
docker build -t non-root-demo .
```

---

## 9. Docker Run Command

```bash
docker run --rm non-root-demo
```

---

## 10. Expected Output

```text
Running as UID=100, GID=101
Successfully wrote to /app/output.txt
```

*(Exact UID/GID numbers like `100` and `101` are non-zero, proving the process is **not** running as `root`, which is `UID=0`.)*

---

## 11. How Docker Executes the Instructions Internally

1. **Build as `root`:** Lines 1–5 run as `root` so Docker has permission to create users (`adduser`) and change directory ownership (`chown`).
2. **Switching identity (`USER appuser`):** Docker records `appuser` in the image's user metadata.
3. **Container startup:** When `docker run` launches the container, the Linux kernel starts `python app.py` under `appuser`'s UID/GID. The process cannot install system packages, modify `/etc`, or read `/root`.

---

## 12. Common Errors and Troubleshooting

| Error | Cause | Solution |
| :--- | :--- | :--- |
| `PermissionError: [Errno 13] Permission denied: '/app/output.txt'` | Forgot `chown -R appuser:appgroup /app`, so `/app` is still owned by `root`. | Add `RUN chown -R appuser:appgroup /app` before `USER appuser`. |
| `addgroup: command not found` | Using a Debian/Ubuntu base image instead of Alpine. | On Debian/Ubuntu, use `groupadd -r appgroup && useradd -r -g appgroup appuser`. |
| `unable to find user appuser` | `USER appuser` was placed *before* `RUN adduser ...`. | Always create the user with `RUN` first, then switch with `USER`. |

---

## 13. Practical Exercise

1. Verify the active user inside a container using `whoami` and `id`:
   ```bash
   docker run --rm non-root-demo whoami
   docker run --rm non-root-demo id
   ```
2. Try installing a system package as `appuser` to confirm privileges are restricted:
   ```bash
   docker run --rm non-root-demo apk add curl
   ```
   It will fail with a permission error—which is exactly what we want for security!

---

## 14. What We Learned

- Running containers as `root` (`UID=0`) increases the blast radius if an app is compromised.
- Create a dedicated non-root user (`addgroup` / `adduser` on Alpine) and switch to it with `USER`.
- Use `COPY --chown` and `chown` so the non-root user owns the directories it needs to write to.

---

## 15. What the Next Lesson Introduces

In [Lesson 09: Docker HEALTHCHECK](../09-docker-healthcheck/README.md), you will build a Flask web app with a `/health` endpoint and teach Docker how to monitor whether your container is `starting`, `healthy`, or `unhealthy`.
