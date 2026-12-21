# Lesson 05: Port Mapping

## 1. What We Are Learning

Containers run in their own isolated network by default. Even if a web app runs inside a container on port `5000`, your browser on your computer cannot reach it unless you map a port. In this lesson, you will learn:

- How to document a container's listening port with `EXPOSE`.
- The difference between a **container port** and a **host port**.
- How `docker run -p` forwards traffic from your computer into the container.
- Why apps inside Docker must listen on `0.0.0.0` instead of `127.0.0.1`.

---

## 2. Prerequisites

- Completion of [Lesson 04: Environment Variables](../04-environment-variables/README.md).
- Docker installed and running.

---

## 3. Complete Dockerfile

```dockerfile
FROM python:3.12-alpine
WORKDIR /app
COPY app.py .
EXPOSE 5000
CMD ["python", "app.py"]
```

---

## 4. Line-by-Line Explanation

**LINE 1:**
```dockerfile
FROM python:3.12-alpine
```
- **What is it?** Uses the official Python 3.12 image based on Alpine Linux.
- **Why do we need it?** Our web server is written in Python (`app.py`), so we need Python pre-installed.
- **What does it do?** Loads `python:3.12-alpine` as the base image.

**LINE 2:**
```dockerfile
WORKDIR /app
```
- **What is it?** Sets `/app` as the working directory inside the container.
- **Why do we need it?** Keeps our application files organized in a dedicated folder instead of the root `/` directory.
- **What does it do?** Creates `/app` (if it does not exist) and sets it as the current directory.

**LINE 3:**
```dockerfile
COPY app.py .
```
- **What is it?** Copies `app.py` from your computer into `/app/app.py` inside the image.
- **Why do we need it?** The container needs our Python script to run it.
- **What does it do?** Copies `app.py` into the current `WORKDIR` (`/app`).

**LINE 4:**
```dockerfile
EXPOSE 5000
```
- **What is it?** `EXPOSE` documents that the application inside the container listens on port `5000`.
- **Why do we need it?** It tells anyone reading the `Dockerfile` (and tools like Docker Desktop) which port the container uses.
- **Important:** `EXPOSE` does **not** actually publish or open the port to your computer! You still need `-p` in `docker run` to access it from outside the container.

**LINE 5:**
```dockerfile
CMD ["python", "app.py"]
```
- **What is it?** Runs `python app.py` when the container starts.
- **Why do we need it?** Starts our HTTP server on `0.0.0.0:5000`.
- **What does it do?** Launches the Python process in the foreground so the container stays running and serves requests.

---

## 5. Explanation of Every New Docker Keyword

| Keyword | Purpose | Does It Open the Port on Your Computer? |
| :--- | :--- | :--- |
| `EXPOSE` | Documents the port the containerized app listens on. | **No** — you must use `-p` (or `-P`) with `docker run`. |

### Host Port vs Container Port (`-p HOST:CONTAINER`)

When you run:
```bash
docker run --rm -p 8080:5000 python-port-demo
```
- `8080` is the **host port** (on your computer).
- `5000` is the **container port** (inside the container, where `app.py` listens).

Your browser connects to `http://localhost:8080`, and Docker forwards that request to port `5000` inside the container.

---

## 6. Folder Structure

```text
05-port-mapping/
├── Dockerfile
├── app.py
└── README.md
```

---

## 7. Step-by-Step Execution

Navigate into the lesson directory:

```bash
cd 05-port-mapping
```

---

## 8. Docker Build Command

```bash
docker build -t python-port-demo .
```

---

## 9. Docker Run Command

Map host port `8080` to container port `5000`:

```bash
docker run --rm -p 8080:5000 python-port-demo
```

Open your browser or use `curl` in a second terminal:

```bash
curl http://localhost:8080
```

Press `Ctrl + C` in the container terminal to stop the server.

---

## 10. Expected Output

In the terminal running the container:

```text
Server listening on http://0.0.0.0:5000
172.17.0.1 - - [date] "GET / HTTP/1.1" 200 -
```

In your browser or `curl` output:

```text
Hello from the Python web server inside Docker!
```

---

## 11. How Docker Executes the Instructions Internally

1. **Container network namespace:** Each container gets its own virtual network interface and IP address (e.g., `172.17.0.2`).
2. **Port forwarding (`-p 8080:5000`):** Docker sets up a network bridge rule on your host machine: any traffic arriving at `localhost:8080` is routed to `172.17.0.2:5000`.
3. **Why `0.0.0.0` in `app.py`:** Inside the container, `127.0.0.1` only accepts connections from inside the container itself. Listening on `0.0.0.0` tells Python to accept connections arriving from the Docker bridge network too.

---

## 12. Common Errors and Troubleshooting

| Error | Cause | Solution |
| :--- | :--- | :--- |
| `port is already allocated` | Another app or container is already using port `8080` on your computer. | Choose a different host port, e.g. `-p 8081:5000`, while keeping `5000` on the right side. |
| Connection reset / empty reply from server | The app inside the container is listening on `127.0.0.1` instead of `0.0.0.0`. | Bind the server to `0.0.0.0` inside `app.py`. |
| Browser cannot connect even though container is running | Forgot `-p 8080:5000` (assuming `EXPOSE 5000` was enough). | Always pass `-p <host_port>:<container_port>` to `docker run`. |

---

## 13. Practical Exercise

1. Run the container on a different host port, such as `9090`:
   ```bash
   docker run --rm -p 9090:5000 python-port-demo
   ```
   Verify it works at `http://localhost:9090`.
2. Try running **two** containers at the same time from the same image—one on `-p 8081:5000` and another (in detached mode `-d`) on `-p 8082:5000`. Both apps listen on `5000` inside their own containers without conflicting!

---

## 14. What We Learned

- `EXPOSE` documents the port your container listens on, but does not publish it.
- `-p HOST_PORT:CONTAINER_PORT` maps a port on your computer to a port inside the container.
- Server applications in containers must bind to `0.0.0.0` so forwarded traffic can reach them.

---

## 15. What the Next Lesson Introduces

In [Lesson 06: Volumes and Data Persistence](../06-volumes-and-persistence/README.md), you will learn why data written inside a container disappears when the container is removed, and how to save data permanently using Docker **volumes**.
