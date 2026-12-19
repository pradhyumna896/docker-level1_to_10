# Lesson 03: Copying Files into Containers

## 1. What We Are Learning

So far, our containers only used files that came from the base image or package manager. In real projects, you need to put your own source code, HTML pages, or configuration files inside the image. In this lesson, you will learn:

- How to set the active directory inside an image using `WORKDIR`.
- How to copy files from your computer into an image using `COPY`.
- How to serve a custom web page using an Nginx container.
- How the container filesystem relates to your local folder.

---

## 2. Prerequisites

- Completion of [Lesson 02: Creating a Custom Image](../02-custom-image/README.md).
- Docker installed and running.

---

## 3. Complete Dockerfile

```dockerfile
FROM nginx:1.27-alpine
WORKDIR /usr/share/nginx/html
COPY index.html .
CMD ["nginx", "-g", "daemon off;"]
```

---

## 4. Line-by-Line Explanation

**LINE 1:**
```dockerfile
FROM nginx:1.27-alpine
```
- **What is it?** Uses the official Nginx web server image built on Alpine Linux.
- **Why do we need it?** Instead of installing Nginx manually, we start from an image that already has Nginx configured and ready to serve static web pages.
- **What does it do?** Loads `nginx:1.27-alpine` as the base layer.

**LINE 2:**
```dockerfile
WORKDIR /usr/share/nginx/html
```
- **What is it?** `WORKDIR` sets the current working directory inside the image for all following instructions (`COPY`, `RUN`, `CMD`, etc.).
- **Why do we need it?** By default, Nginx serves HTML files from `/usr/share/nginx/html`. Setting `WORKDIR` to that path lets us use relative paths like `.` instead of repeating the long path. If the directory does not exist, Docker creates it automatically.
- **What does it do?** Changes the container's active directory to `/usr/share/nginx/html`.

**LINE 3:**
```dockerfile
COPY index.html .
```
- **What is it?** `COPY` copies files or folders from your local machine (the build context) into the image's filesystem.
- **Why do we need it?** The base `nginx` image has a default welcome page. We want to replace it with our own `index.html`.
- **What does it do?** Copies `index.html` from the `03-copy-and-workdir` folder on your computer into `.` inside the container, which resolves to `/usr/share/nginx/html/index.html` because of `WORKDIR`.

**LINE 4:**
```dockerfile
CMD ["nginx", "-g", "daemon off;"]
```
- **What is it?** Starts the Nginx web server in the foreground.
- **Why do we need `daemon off;`?** By default, Nginx runs as a background daemon. In Docker, if the main process goes into the background, the container thinks the job is done and immediately exits! `daemon off;` keeps Nginx in the foreground so the container stays alive.
- **What does it do?** Runs `nginx` with the global directive `daemon off;` when the container starts.

---

## 5. Explanation of Every New Docker Keyword

| Keyword | Purpose | When It Runs |
| :--- | :--- | :--- |
| `WORKDIR` | Sets the working directory inside the image (creates it if missing). | Build time & Run time |
| `COPY` | Copies files/directories from your local build context into the image. | Build time |

---

## 6. Folder Structure

```text
03-copy-and-workdir/
├── Dockerfile
├── index.html
└── README.md
```

---

## 7. Step-by-Step Execution

Navigate into the lesson directory:

```bash
cd 03-copy-and-workdir
```

---

## 8. Docker Build Command

Build the image and tag it `my-nginx-site`:

```bash
docker build -t my-nginx-site .
```

---

## 9. Docker Run Command

Run the container and map port `8080` on your machine to port `80` inside the container (we will explore port mapping in detail in Lesson 05):

```bash
docker run --rm -p 8080:80 my-nginx-site
```

Open your web browser and visit: `http://localhost:8080`

Press `Ctrl + C` in your terminal to stop the container when you are done.

---

## 10. Expected Output

In your browser at `http://localhost:8080`, you should see the heading:

> **Hello from Nginx inside Docker!**
>
> This HTML file was copied into the container using COPY and WORKDIR.

In your terminal, Nginx logs each page request, similar to:

```text
172.17.0.1 - - [date] "GET / HTTP/1.1" 200 236 "-" "Mozilla/5.0 ..."
```

---

## 11. How Docker Executes the Instructions Internally

1. **Build context:** When you run `docker build -t my-nginx-site .`, Docker packages `Dockerfile` and `index.html` from your current folder and sends them to the Docker daemon.
2. **Container filesystem:** Inside the container, the filesystem is completely separate from your computer's filesystem. `COPY index.html .` writes a copy of `index.html` into the image layer at `/usr/share/nginx/html/index.html`.
3. **Isolation:** If you edit `index.html` on your computer *after* building the image, the running container still shows the old file until you rebuild the image (unless you use volumes, covered in Lesson 06).

---

## 12. Common Errors and Troubleshooting

| Error | Cause | Solution |
| :--- | :--- | :--- |
| `COPY failed: file not found in build context` | `index.html` is missing, misspelled, or you ran `docker build` from the wrong folder. | Ensure you are inside `03-copy-and-workdir/` and `index.html` exists in the same folder. |
| Browser shows "This site can't be reached" | Forgot `-p 8080:80` when running `docker run`, or port `8080` is already in use. | Include `-p 8080:80`, or try another host port like `-p 8081:80`. |
| Container exits immediately | Missing `daemon off;` in Nginx `CMD`. | Keep `CMD ["nginx", "-g", "daemon off;"]` so Nginx stays in the foreground. |

---

## 13. Practical Exercise

1. Edit `index.html` to add a second paragraph or change the heading color using inline CSS.
2. Rebuild the image: `docker build -t my-nginx-site .`.
3. Run the container again with `docker run --rm -p 8080:80 my-nginx-site` and refresh `http://localhost:8080`.
4. Inspect the container's filesystem directly by running a shell inside a temporary container:
   ```bash
   docker run --rm my-nginx-site ls -la
   ```
   Notice that `ls -la` lists `/usr/share/nginx/html` automatically because `WORKDIR` set that as the starting directory!

---

## 14. What We Learned

- `WORKDIR` sets the working directory inside the container and creates it if needed.
- `COPY` copies files from your local build context into the image filesystem.
- Containers have their own isolated filesystem separate from your host machine.
- Web servers like Nginx must run in the foreground (`daemon off;`) inside Docker containers.

---

## 15. What the Next Lesson Introduces

In [Lesson 04: Environment Variables](../04-environment-variables/README.md), you will learn how to configure containers dynamically using `ENV`, and understand the key difference between `ENV` and `ARG`.
