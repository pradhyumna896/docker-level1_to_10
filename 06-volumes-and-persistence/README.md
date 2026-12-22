# Lesson 06: Volumes and Data Persistence

## 1. What We Are Learning

By default, everything a container writes to its own filesystem is temporary. When the container is removed, that data disappears forever. In this lesson, you will learn:

- Why container data disappears when a container is deleted.
- What a Docker **volume** is and how it persists data.
- How `VOLUME` in a `Dockerfile` works compared to `-v` in `docker run`.
- How to share a persistent named volume across multiple container runs.

---

## 2. Prerequisites

- Completion of [Lesson 05: Port Mapping](../05-port-mapping/README.md).
- Docker installed and running.

---

## 3. Complete Dockerfile

```dockerfile
FROM python:3.12-alpine
WORKDIR /app
COPY app.py .
VOLUME /data
CMD ["python", "app.py"]
```

---

## 4. Line-by-Line Explanation

**LINE 1:**
```dockerfile
FROM python:3.12-alpine
```
- **What is it?** Uses Python 3.12 on Alpine Linux as the base image.
- **Why do we need it?** Our persistence demo script (`app.py`) is written in Python.

**LINE 2:**
```dockerfile
WORKDIR /app
```
- **What is it?** Sets `/app` as the working directory inside the container.
- **Why do we need it?** Keeps our application script separate from `/data`.

**LINE 3:**
```dockerfile
COPY app.py .
```
- **What is it?** Copies `app.py` into `/app/app.py`.
- **Why do we need it?** `app.py` appends a timestamp to `/data/visits.txt` every time the container runs and prints all saved lines.

**LINE 4:**
```dockerfile
VOLUME /data
```
- **What is it?** `VOLUME` declares `/data` as a mount point for external storage outside the container's writable layer.
- **Why do we need it?** It signals to Docker (and users) that `/data` holds persistent data that should outlive the container.
- **What does it do?** If you run the container *without* `-v`, Docker creates an anonymous (unnamed) volume at `/data`. When you pass `-v my-data:/data`, Docker mounts your named volume there instead.

**LINE 5:**
```dockerfile
CMD ["python", "app.py"]
```
- **What is it?** Runs `python app.py` each time the container starts.

---

## 5. Explanation of Every New Docker Keyword

| Keyword | Purpose | When It Applies |
| :--- | :--- | :--- |
| `VOLUME` | Declares a directory path inside the container as a mount point for persistent storage. | Run time |

### `Dockerfile` `VOLUME` vs `docker run -v`

- **`VOLUME /data` in `Dockerfile`:** Creates a mount point, but if you run with `--rm` and no `-v`, Docker deletes the anonymous volume when the container is removed! Also, any `RUN` commands *after* `VOLUME /data` cannot reliably modify files inside `/data` during build.
- **`docker run -v <volume_name>:/data`:** Attaches a **named volume** managed by Docker. Even if you delete the container (`--rm`), the named volume stays on disk and can be reused by the next container.

> **Best Practice:** In production, teams often omit `VOLUME` from the `Dockerfile` and configure `-v` at `docker run` time (or in orchestration tools) for full control. Learning `VOLUME` here helps you recognize it in existing Dockerfiles.

---

## 6. Folder Structure

```text
06-volumes-and-persistence/
├── Dockerfile
├── app.py
└── README.md
```

---

## 7. Step-by-Step Execution

Navigate into the lesson directory:

```bash
cd 06-volumes-and-persistence
```

---

## 8. Docker Build Command

```bash
docker build -t volume-demo .
```

---

## 9. Docker Run Command

First, run **without** a named volume twice to see data disappear:

```bash
docker run --rm volume-demo
docker run --rm volume-demo
```

Each time, `Total recorded runs` is `1` because `--rm` deletes the container and its anonymous volume!

Now, run **with** a named volume called `lesson06-data` multiple times:

```bash
docker run --rm -v lesson06-data:/data volume-demo
docker run --rm -v lesson06-data:/data volume-demo
docker run --rm -v lesson06-data:/data volume-demo
```

*(This command works identically on Linux, macOS, and Windows PowerShell/CMD.)*

When you are finished experimenting, you can remove the named volume with:

```bash
docker volume rm lesson06-data
```

---

## 10. Expected Output

After running three times with `-v lesson06-data:/data`, the third run prints:

```text
Total recorded runs: 3
  - Container run at: 2026-12-29 12:10:01 UTC
  - Container run at: 2026-12-29 12:10:05 UTC
  - Container run at: 2026-12-29 12:10:09 UTC
```

Even though `--rm` deleted each container immediately after it finished, the data survived inside `lesson06-data`!

---

## 11. How Docker Executes the Instructions Internally

1. **Container writable layer:** Normally, files written inside a container go into a thin writable layer tied to that container's lifecycle. Deleting the container deletes that layer.
2. **Volume mount:** When you pass `-v lesson06-data:/data`, Docker creates a storage directory managed by Docker on your host machine and mounts it directly over `/data` inside the container.
3. **Bypassing the container layer:** Any reads or writes to `/data` go straight to the `lesson06-data` volume on the host, completely independent of the container's lifecycle.

---

## 12. Common Errors and Troubleshooting

| Error | Cause | Solution |
| :--- | :--- | :--- |
| Data still disappears between runs | Forgot `-v lesson06-data:/data` and used `--rm`. | Always specify a named volume `-v <name>:/data` when running with `--rm`. |
| `docker volume rm` says "volume is in use" | A stopped container is still attached to the volume. | Remove the stopped container first (`docker rm <container_id>`), then run `docker volume rm`. |
| Windows path error when trying bind mounts | Using relative paths or wrong syntax for host folders. | Use a **named volume** (`-v lesson06-data:/data`) as shown above, or an absolute path like `-v ${PWD}/data:/data` in PowerShell. |

---

## 13. Practical Exercise

1. Run `docker volume ls` to see `lesson06-data` listed on your machine.
2. Inspect its details with `docker volume inspect lesson06-data`.
3. Run a completely different Alpine container attached to the **same** volume and read the file directly:
   ```bash
   docker run --rm -v lesson06-data:/data alpine:3.20 cat /data/visits.txt
   ```
   This proves that volumes can even be shared between different containers!

---

## 14. What We Learned

- Container filesystems are ephemeral—data inside them is lost when the container is removed.
- Docker **named volumes** (`-v name:/path`) store data outside the container so it persists across restarts and replacements.
- `VOLUME` in a `Dockerfile` marks a mount point, while `docker run -v` controls which volume is attached.

---

## 15. What the Next Lesson Introduces

In [Lesson 07: Multi-Stage Builds](../07-multi-stage-build/README.md), you will learn how to use multiple `FROM` stages (`AS` and `COPY --from`) to separate build tools from your final runtime image and dramatically shrink image size.
