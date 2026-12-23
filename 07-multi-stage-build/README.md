# Lesson 07: Multi-Stage Builds

## 1. What We Are Learning

To compile code or install certain packages, you often need heavy build tools like `gcc` or C compilers. However, your running app does not need a compiler in production—keeping it there wastes disk space, slows down deployments, and increases security risk. In this lesson, you will learn:

- How to use multiple `FROM` instructions in a single `Dockerfile`.
- How to name a build stage with `AS`.
- How to copy only the finished artifacts into a clean runtime stage using `COPY --from`.
- Why multi-stage builds produce much smaller, safer images.

---

## 2. Prerequisites

- Completion of [Lesson 06: Volumes and Data Persistence](../06-volumes-and-persistence/README.md).
- Docker installed and running.

---

## 3. Complete Dockerfile

```dockerfile
# Stage 1: Build stage
FROM python:3.12-alpine AS builder
WORKDIR /build
RUN apk add --no-cache gcc musl-dev
RUN python -m venv /opt/venv
COPY app.py .
RUN /opt/venv/bin/python -m py_compile app.py

# Stage 2: Runtime stage
FROM python:3.12-alpine
WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY --from=builder /build/app.py .
ENV PATH="/opt/venv/bin:$PATH"
CMD ["python", "app.py"]
```

---

## 4. Line-by-Line Explanation

**LINE 1 (Comment):**
```dockerfile
# Stage 1: Build stage
```
- Lines starting with `#` are comments ignored by Docker. They help organize multi-stage Dockerfiles clearly.

**LINE 2:**
```dockerfile
FROM python:3.12-alpine AS builder
```
- **What is it?** Starts the first build stage and names it `builder` using `AS`.
- **Why do we need it?** Naming the stage lets us reference it later in `COPY --from=builder`.

**LINE 3:**
```dockerfile
WORKDIR /build
```
- **What is it?** Sets `/build` as the working directory inside the `builder` stage.

**LINE 4:**
```dockerfile
RUN apk add --no-cache gcc musl-dev
```
- **What is it?** Installs C compiler tools (`gcc` and `musl-dev`) into the `builder` stage.
- **Why do we need it?** Many Python packages need a C compiler when installed. Because this is in Stage 1, these heavy tools will **not** end up in our final image!

**LINE 5:**
```dockerfile
RUN python -m venv /opt/venv
```
- **What is it?** Creates a self-contained Python virtual environment at `/opt/venv`.
- **Why do we need it?** Putting dependencies in `/opt/venv` makes it easy to copy the entire environment into Stage 2 in a single `COPY --from` line.

**LINE 6:**
```dockerfile
COPY app.py .
```
- **What is it?** Copies `app.py` into `/build/app.py` inside the `builder` stage.

**LINE 7:**
```dockerfile
RUN /opt/venv/bin/python -m py_compile app.py
```
- **What is it?** Runs Python's syntax/bytecode compiler on `app.py` during the build.
- **Why do we need it?** Catches syntax errors at build time before the runtime stage is even created.

**LINE 9 (Comment):**
```dockerfile
# Stage 2: Runtime stage
```
- Marks the beginning of the final production/runtime stage.

**LINE 10:**
```dockerfile
FROM python:3.12-alpine
```
- **What is it?** Starts a brand-new, clean image from `python:3.12-alpine`.
- **Why do we need it?** Everything from Stage 1 (`gcc`, `musl-dev`, `/build`) is left behind unless we explicitly copy it!

**LINE 11:**
```dockerfile
WORKDIR /app
```
- **What is it?** Sets `/app` as the working directory in the final runtime stage.

**LINE 12:**
```dockerfile
COPY --from=builder /opt/venv /opt/venv
```
- **What is it?** `COPY --from=builder` copies `/opt/venv` from Stage 1 (`builder`) into `/opt/venv` in Stage 2.
- **Why do we need it?** Transfers our prepared Python environment without bringing `gcc` or `musl-dev`.

**LINE 13:**
```dockerfile
COPY --from=builder /build/app.py .
```
- **What is it?** Copies `app.py` from Stage 1 into `/app/app.py` in Stage 2.

**LINE 14:**
```dockerfile
ENV PATH="/opt/venv/bin:$PATH"
```
- **What is it?** Prepends `/opt/venv/bin` to the system `PATH`.
- **Why do we need it?** Ensures that running `python` automatically uses the virtual environment at `/opt/venv/bin/python`.

**LINE 15:**
```dockerfile
CMD ["python", "app.py"]
```
- **What is it?** Runs `app.py` using the virtual environment's Python when the container starts.

---

## 5. Explanation of Every New Docker Keyword

| Keyword | Purpose |
| :--- | :--- |
| `AS <name>` | Gives a `FROM` stage a friendly name so later stages can copy from it. |
| `COPY --from=<stage>` | Copies files from an earlier build stage instead of from your local computer. |

---

## 6. Folder Structure

```text
07-multi-stage-build/
├── Dockerfile
├── app.py
└── README.md
```

---

## 7. Step-by-Step Execution

Navigate into the lesson directory:

```bash
cd 07-multi-stage-build
```

---

## 8. Docker Build Command

```bash
docker build -t multistage-demo .
```

You can also build *only* Stage 1 to compare image sizes:

```bash
docker build --target builder -t multistage-builder-only .
docker images multistage*
```

---

## 9. Docker Run Command

```bash
docker run --rm multistage-demo
```

---

## 10. Expected Output

```text
Hello from a multi-stage Docker build!
Python executable: /opt/venv/bin/python
```

And if you compare `docker images multistage*`, `multistage-demo` will be **over 100 MB smaller** than `multistage-builder-only` because `gcc` and `musl-dev` were discarded!

---

## 11. How Docker Executes the Instructions Internally

1. **Stage 1 (`builder`):** Docker executes instructions 2–7 in a temporary build graph.
2. **Stage 2 (runtime):** Docker starts fresh from `python:3.12-alpine`. It pulls only `/opt/venv` and `/build/app.py` across from the `builder` stage.
3. **Discarding Stage 1:** Only the final stage becomes the `multistage-demo` image. Stage 1 layers stay in Docker's build cache for fast rebuilds, but are not shipped in the final image.

---

## 12. Common Errors and Troubleshooting

| Error | Cause | Solution |
| :--- | :--- | :--- |
| `COPY --from=builder: stage not found` | Typo in the stage name after `AS` or `--from=`. | Make sure `AS builder` matches `COPY --from=builder`. |
| `python: not found` or wrong Python used | Forgot `ENV PATH="/opt/venv/bin:$PATH"`. | Add `/opt/venv/bin` to `PATH` in Stage 2. |
| Final image is still huge | Installed build tools in Stage 2 instead of Stage 1. | Keep compilers and build-only tools strictly inside the `builder` stage. |

---

## 13. Practical Exercise

1. Run `docker build --target builder -t multistage-builder-only .` and `docker build -t multistage-demo .`.
2. Run `docker images` and compare the `SIZE` column of both images.
3. Verify `gcc` is **not** present in the final image by running:
   ```bash
   docker run --rm multistage-demo which gcc
   ```
   It should exit without finding `gcc`, proving your runtime image is clean!

---

## 14. What We Learned

- Multi-stage builds use multiple `FROM` statements in one `Dockerfile`.
- `AS` names a stage, and `COPY --from=<name>` copies artifacts from it.
- Separating the **build stage** from the **runtime stage** keeps final images small, fast, and secure.

---

## 15. What the Next Lesson Introduces

In [Lesson 08: Running Containers as Non-Root Users](../08-non-root-container/README.md), you will learn how to create a dedicated user with `USER` and set proper file permissions to harden container security.
