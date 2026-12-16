# Docker From Zero to Advanced – 10 Practical Dockerfiles

A beginner-friendly, hands-on Docker learning repository containing **10 progressive Dockerfile lessons**—from a 2-line container up to a secure, multi-stage, health-checked production image.

Every single lesson includes a working `Dockerfile`, any supporting app files, and a dedicated `README.md` with **line-by-line explanations**, internal execution details, expected outputs, troubleshooting tables, and a practical exercise.

---

## Who This Repository Is For

- **Complete beginners** who have never written a `Dockerfile` before.
- **Students and developers** who want to understand *how* and *why* each Docker instruction works rather than copy-pasting snippets.
- **Self-learners** looking for a structured, step-by-step path from basics to production best practices.

> **Scope Note:** These 10 lessons focus strictly on mastering single-container `Dockerfile`s and the Docker CLI. Multi-container orchestration tools like **Docker Compose** are intentionally outside the scope of this repository so you can build a rock-solid foundation first.

---

## Learning Roadmap (01 to 10)

| # | Lesson | Difficulty | Key Concepts & Instructions | Link |
| :---: | :--- | :--- | :--- | :--- |
| 01 | **Your First Dockerfile** | Beginner | `FROM`, `CMD`, lightweight `alpine` base, `docker build`, `docker run` | [01-basic-dockerfile](./01-basic-dockerfile/README.md) |
| 02 | **Creating a Custom Image** | Beginner | `RUN`, `apk add --no-cache`, image layers, build cache | [02-custom-image](./02-custom-image/README.md) |
| 03 | **Copying Files into Containers** | Beginner | `WORKDIR`, `COPY`, serving static HTML with Nginx | [03-copy-and-workdir](./03-copy-and-workdir/README.md) |
| 04 | **Environment Variables** | Beginner+ | `ENV`, runtime `-e` overrides, `ENV` vs `ARG` | [04-environment-variables](./04-environment-variables/README.md) |
| 05 | **Port Mapping** | Intermediate | `EXPOSE`, host vs container ports, `docker run -p`, `0.0.0.0` | [05-port-mapping](./05-port-mapping/README.md) |
| 06 | **Volumes and Data Persistence** | Intermediate | `VOLUME`, named volumes (`-v`), ephemeral container storage | [06-volumes-and-persistence](./06-volumes-and-persistence/README.md) |
| 07 | **Multi-Stage Builds** | Intermediate+ | Multiple `FROM` stages, `AS`, `COPY --from`, shrinking image size | [07-multi-stage-build](./07-multi-stage-build/README.md) |
| 08 | **Running Containers as Non-Root Users** | Advanced | `USER`, `adduser`/`addgroup`, `COPY --chown`, least privilege | [08-non-root-container](./08-non-root-container/README.md) |
| 09 | **Docker HEALTHCHECK** | Advanced | `HEALTHCHECK`, `--interval`, `--timeout`, `--retries`, Flask `/health` | [09-docker-healthcheck](./09-docker-healthcheck/README.md) |
| 10 | **Advanced Production-Ready Dockerfile** | Production | Multi-stage + caching + `.dockerignore` + non-root + `HEALTHCHECK` + `gunicorn` | [10-advanced-production-dockerfile](./10-advanced-production-dockerfile/README.md) |

---

## Prerequisites & Installation

You only need **Docker** installed on your computer:

- **Windows & macOS:** Install [Docker Desktop](https://www.docker.com/products/docker-desktop/).
- **Linux:** Install [Docker Engine](https://docs.docker.com/engine/install/) for your distribution.

### Verify Your Docker Installation

Open a terminal (PowerShell/CMD on Windows, Terminal on macOS/Linux) and run:

```bash
docker --version
docker run --rm hello-world
```

If Docker prints a version number and the `Hello from Docker!` welcome message, you are ready to start.

---

## How to Clone and Navigate the Repository

1. **Clone the repository:**
   ```bash
   git clone https://github.com/<your-username>/docker-from-zero-to-advanced.git
   cd docker-from-zero-to-advanced
   ```

2. **Navigate to any lesson:**
   ```bash
   cd 01-basic-dockerfile
   ```

3. **Follow the lesson's `README.md`:**
   Read the line-by-line explanation, run the `docker build` and `docker run` commands, and complete the practical exercise before moving to the next folder.

---

## Recommended Learning Order

Follow the folders strictly in numerical order from **01 → 10**:

1. **Lessons 01–04 (Core Foundations):** Images, layers, copying files, and environment variables.
2. **Lessons 05–06 (Networking & Storage):** Exposing ports and persisting data with volumes.
3. **Lessons 07–09 (Optimization, Security & Reliability):** Multi-stage builds, non-root users, and health checks.
4. **Lesson 10 (Capstone):** Everything combined into a production-ready Python/Gunicorn container.

---

## Important Docker Commands Cheat Sheet

| Task | Command |
| :--- | :--- |
| Build an image from the current folder | `docker build -t <image-name> .` |
| Build without using cache | `docker build --no-cache -t <image-name> .` |
| Run a container and auto-remove when it exits | `docker run --rm <image-name>` |
| Run in background (detached) with port mapping | `docker run -d --name <name> -p 8080:5000 <image-name>` |
| Run with an environment variable override | `docker run --rm -e APP_ENV=production <image-name>` |
| Run with a persistent named volume | `docker run --rm -v my-data:/data <image-name>` |
| List running containers | `docker ps` |
| List all containers (including stopped) | `docker ps -a` |
| View container logs | `docker logs <container-name>` |
| Open a shell inside a running container | `docker exec -it <container-name> sh` |
| Stop and remove a container | `docker stop <name> && docker rm <name>` |
| List local images | `docker images` |
| Remove an image | `docker rmi <image-name>` |
| List and remove volumes | `docker volume ls` / `docker volume rm <volume-name>` |

---

## Contributing

Contributions that make explanations clearer for beginners or fix typos are welcome:

1. Fork the repository and create a new branch (`git checkout -b fix/lesson-typo`).
2. Keep explanations beginner-friendly, concise, and consistent with the 16-section lesson template.
3. Test your `Dockerfile` locally with `docker build` and `docker run` before opening a Pull Request.

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](./LICENSE) file for details.
