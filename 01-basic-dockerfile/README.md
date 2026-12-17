# Lesson 01: Your First Dockerfile

## 1. What We Are Learning

In this lesson, you will write and run your very first `Dockerfile`. You will learn:

- What a `Dockerfile` is and why we use it.
- How to choose a lightweight base image with `FROM`.
- How to define a default startup command with `CMD`.
- How to build a Docker image and run a container from it.

Think of a `Dockerfile` as a recipe card. It gives Docker step-by-step instructions to build a **Docker image** (a packaged, ready-to-run template). When you run that image, Docker creates a **container** (a live, isolated running instance of the image).

---

## 2. Prerequisites

- Docker Desktop (Windows or macOS) or Docker Engine (Linux) installed and running.
- A terminal (PowerShell or Command Prompt on Windows, Terminal on macOS/Linux).
- Basic familiarity with `cd` to change directories.

---

## 3. Complete Dockerfile

```dockerfile
FROM alpine:3.20
CMD ["echo", "Hello from my first Docker container!"]
```

---

## 4. Line-by-Line Explanation

**LINE 1:**
```dockerfile
FROM alpine:3.20
```
- **What is it?** `FROM` sets the starting base image for your build.
- **Why do we need it?** Every container needs a minimal operating system or runtime environment to start from. Without `FROM`, Docker does not know what base filesystem or tools to use.
- **What does it do?** It tells Docker to download (if not already cached) and use the official `alpine` Linux image, version `3.20`.
- **Why `alpine:3.20`?** Alpine Linux is tiny (around 7–8 MB) compared to full distributions like Ubuntu (~78 MB), making downloads and builds very fast. Pinning a version tag like `3.20` instead of `latest` ensures consistent builds over time.

**LINE 2:**
```dockerfile
CMD ["echo", "Hello from my first Docker container!"]
```
- **What is it?** `CMD` sets the default command that runs when a container starts from this image.
- **Why do we need it?** A container is meant to run a task or process. `CMD` tells Docker what to execute as soon as the container boots up.
- **What does it do?** It runs the Linux `echo` command with the message `"Hello from my first Docker container!"`.
- **Why the square brackets `["..."]`?** This is called the **exec form** (JSON array syntax). Docker runs `echo` directly without wrapping it in a shell, which is cleaner and the recommended best practice.

---

## 5. Explanation of Every New Docker Keyword

| Keyword | Purpose | When It Runs |
| :--- | :--- | :--- |
| `FROM` | Specifies the base image to build upon. Must be the first instruction (except optional `ARG`). | Build time |
| `CMD` | Defines the default command and arguments executed when a container starts. | Run time |

---

## 6. Folder Structure

```text
01-basic-dockerfile/
├── Dockerfile
└── README.md
```

---

## 7. Step-by-Step Execution

Open your terminal and navigate into this lesson's folder:

**Linux / macOS:**
```bash
cd 01-basic-dockerfile
```

**Windows (PowerShell / CMD):**
```powershell
cd 01-basic-dockerfile
```

---

## 8. Docker Build Command

Run `docker build` to turn the `Dockerfile` into an image named `hello-docker`:

```bash
docker build -t hello-docker .
```

- `docker build`: Tells Docker to build an image.
- `-t hello-docker`: Tags (names) the image `hello-docker` so it is easy to reference later.
- `.` (dot): Sets the **build context** to the current folder, telling Docker to look for `Dockerfile` here.

---

## 9. Docker Run Command

Run a container from your newly built image:

```bash
docker run --rm hello-docker
```

- `docker run`: Creates and starts a container from the `hello-docker` image.
- `--rm`: Automatically removes the container after it finishes running so your system stays clean.

---

## 10. Expected Output

When building the image, Docker downloads `alpine:3.20` (on the first run) and creates the image. When running `docker run --rm hello-docker`, you should see:

```text
Hello from my first Docker container!
```

After printing the message, the `echo` process exits, and the container stops and is removed because of `--rm`.

---

## 11. How Docker Executes the Instructions Internally

1. **Reading the build context:** Docker CLI sends the current directory (`.`) and the `Dockerfile` to the Docker daemon (the background service that manages containers).
2. **Pulling the base image (`FROM`):** Docker checks if `alpine:3.20` exists in your local image cache. If not, it downloads it from Docker Hub.
3. **Recording metadata (`CMD`):** `CMD` does **not** run `echo` during `docker build`. Instead, Docker saves the command in the image's configuration metadata.
4. **Starting the container (`docker run`):** Docker creates a thin writable layer on top of the read-only image, starts the container, reads the `CMD` metadata, executes `echo`, streams the output to your terminal, and exits.

---

## 12. Common Errors and Troubleshooting

| Error | Cause | Solution |
| :--- | :--- | :--- |
| `Cannot connect to the Docker daemon` | Docker Desktop or the Docker service is not running. | Start Docker Desktop (Windows/macOS) or run `sudo systemctl start docker` (Linux). |
| `unable to evaluate Dockerfile: open Dockerfile: no such file or directory` | You are not in the `01-basic-dockerfile` directory. | Run `cd 01-basic-dockerfile` and check with `ls` (Linux/macOS) or `dir` (Windows). |
| `invalid reference format` | Image tag contains uppercase letters or invalid characters. | Use lowercase letters, numbers, hyphens, or underscores in `-t` (e.g., `hello-docker`). |

---

## 13. Practical Exercise

1. Open `Dockerfile` and change the message inside `CMD` to include your own name, for example:
   ```dockerfile
   CMD ["echo", "Hello! My name is Alex and I built this container."]
   ```
2. Rebuild the image using `docker build -t hello-docker .`.
3. Run it again with `docker run --rm hello-docker` and verify your custom message appears.
4. Try overriding `CMD` at runtime without editing the `Dockerfile`:
   ```bash
   docker run --rm hello-docker echo "Overridden at runtime!"
   ```
   Notice how arguments passed after the image name replace the `CMD` instruction.

---

## 14. What We Learned

- A `Dockerfile` is a text file containing instructions to build a Docker image.
- `FROM` sets the base image (`alpine:3.20` is a fast, minimal Linux base).
- `CMD` defines the default command executed when a container starts.
- `docker build -t <name> .` builds an image, and `docker run --rm <name>` runs and cleans up a container.

---

## 15. What the Next Lesson Introduces

In [Lesson 02: Creating a Custom Image](../02-custom-image/README.md), you will learn how to use the `RUN` instruction to install software packages inside your image and understand how Docker **image layers** work.
