# Lesson 02: Creating a Custom Image

## 1. What We Are Learning

In Lesson 01, our image only printed a message using tools already inside Alpine Linux. In real projects, you need to install your own tools and packages. In this lesson, you will learn:

- How to run commands during the image build using `RUN`.
- How to install a package (`curl`) inside an Alpine image.
- How Docker **image layers** and **build caching** work.
- The difference between build-time (`RUN`) and run-time (`CMD`).

---

## 2. Prerequisites

- Completion of [Lesson 01: Your First Dockerfile](../01-basic-dockerfile/README.md).
- Docker installed and running.

---

## 3. Complete Dockerfile

```dockerfile
FROM alpine:3.20
RUN apk add --no-cache curl
CMD ["curl", "--version"]
```

---

## 4. Line-by-Line Explanation

**LINE 1:**
```dockerfile
FROM alpine:3.20
```
- **What is it?** Sets the base image to Alpine Linux 3.20.
- **Why do we need it?** It provides the base Linux filesystem and package manager (`apk`) that we will use on the next line.
- **What does it do?** Loads `alpine:3.20` as the starting layer of our custom image.

**LINE 2:**
```dockerfile
RUN apk add --no-cache curl
```
- **What is it?** `RUN` executes a command **while the image is being built** and saves the changes into a new image layer.
- **Why do we need it?** Alpine Linux does not come with `curl` pre-installed. We need `RUN` to install it so every container created from this image has `curl` ready to use.
- **What does it do?**
  - `apk` is Alpine Linux's package manager (similar to `apt` on Ubuntu).
  - `add` installs a package.
  - `--no-cache` tells `apk` not to store the downloaded package index locally, keeping the final image smaller.
  - `curl` is the command-line tool for transferring data over URLs.

**LINE 3:**
```dockerfile
CMD ["curl", "--version"]
```
- **What is it?** Sets the default command that runs when a container starts.
- **Why do we need it?** To verify that `curl` was installed successfully and is ready to run inside the container.
- **What does it do?** Runs `curl --version` when the container starts.

---

## 5. Explanation of Every New Docker Keyword

| Keyword | Purpose | When It Runs |
| :--- | :--- | :--- |
| `RUN` | Executes a command inside a temporary build container and commits the filesystem changes as a new read-only layer. | Build time |

**`RUN` vs `CMD`:**
- `RUN` happens **once during `docker build`** to install software or configure files.
- `CMD` happens **every time `docker run` starts a container**.

---

## 6. Folder Structure

```text
02-custom-image/
├── Dockerfile
└── README.md
```

---

## 7. Step-by-Step Execution

Navigate into the lesson directory:

```bash
cd 02-custom-image
```

*(Same command on Linux, macOS, and Windows PowerShell/CMD.)*

---

## 8. Docker Build Command

Build the custom image and tag it `custom-curl`:

```bash
docker build -t custom-curl .
```

Notice what happens if you run `docker build -t custom-curl .` a second time right away: Docker prints `CACHED` for the `RUN` step and finishes almost instantly because nothing changed!

---

## 9. Docker Run Command

Run the container:

```bash
docker run --rm custom-curl
```

---

## 10. Expected Output

You should see `curl` version details printed from inside the container, similar to:

```text
curl 8.x.x (x86_64-alpine-linux-musl) libcurl/8.x.x ...
Release-Date: ...
Protocols: ...
Features: ...
```

*(Exact version numbers depend on the latest `curl` package in Alpine 3.20.)*

---

## 11. How Docker Executes the Instructions Internally

Docker images are built out of **stacked, read-only layers**—like transparent sheets stacked on top of each other:

1. **Layer 1 (`FROM alpine:3.20`):** Loads the base Alpine filesystem layers.
2. **Layer 2 (`RUN apk add --no-cache curl`):** Docker starts a temporary container from Layer 1, executes `apk add --no-cache curl`, captures the new files added to the filesystem, saves them as Layer 2, and deletes the temporary container.
3. **Metadata (`CMD`):** Saves `["curl", "--version"]` in the image config without creating a heavy filesystem layer.
4. **Build Cache:** Docker remembers each instruction and its inputs. If you rebuild without changing Line 1 or Line 2, Docker reuses the cached layers instead of re-downloading `curl`.

---

## 12. Common Errors and Troubleshooting

| Error | Cause | Solution |
| :--- | :--- | :--- |
| `ERROR: unable to select packages: curl (no such package)` or network timeout | No internet connection or DNS issue during `docker build`. | Check your internet connection and Docker DNS settings, then rebuild. |
| `apk: not found` | You used a non-Alpine base image (like `ubuntu` or `debian`) with `apk`. | Use `apt-get update && apt-get install -y curl` on Debian/Ubuntu, or keep `FROM alpine:3.20`. |
| Build still uses old package version | Docker reused a cached `RUN` layer. | Rebuild with `docker build --no-cache -t custom-curl .` to force fresh execution. |

---

## 13. Practical Exercise

1. Update `Dockerfile` to install two packages in a single `RUN` instruction: `curl` and `jq` (a lightweight JSON processor):
   ```dockerfile
   RUN apk add --no-cache curl jq
   ```
2. Change `CMD` to `["jq", "--version"]`.
3. Rebuild with `docker build -t custom-curl .` and run `docker run --rm custom-curl`.
4. Then test `curl` and `jq` together by overriding `CMD` at runtime:
   ```bash
   docker run --rm custom-curl sh -c "curl -s https://httpbin.org/json | jq .slideshow.title"
   ```

---

## 14. What We Learned

- `RUN` executes commands during `docker build` to install packages and modify the image filesystem.
- Each `RUN` instruction creates a new **image layer** that Docker can cache.
- Using `--no-cache` with `apk add` keeps Alpine images small.
- `RUN` modifies the image at build time; `CMD` defines what runs when a container starts.

---

## 15. What the Next Lesson Introduces

In [Lesson 03: Copying Files into Containers](../03-copy-and-workdir/README.md), you will learn how to copy files from your computer into a container using `COPY` and set the working directory using `WORKDIR`.
