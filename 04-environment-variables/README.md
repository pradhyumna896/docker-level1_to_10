# Lesson 04: Environment Variables

## 1. What We Are Learning

Hardcoding settings like app names, modes (`development` vs `production`), or API URLs inside your code makes your image inflexible. In this lesson, you will learn:

- How to define default environment variables using `ENV`.
- How to read environment variables during `RUN` and `CMD`.
- How to override environment variables when starting a container (`docker run -e`).
- The difference between `ENV` and `ARG`.

---

## 2. Prerequisites

- Completion of [Lesson 03: Copying Files into Containers](../03-copy-and-workdir/README.md).
- Docker installed and running.

---

## 3. Complete Dockerfile

```dockerfile
FROM alpine:3.20
ENV APP_NAME="Docker Learner"
ENV APP_ENV="development"
RUN echo "Building image for: $APP_NAME ($APP_ENV)"
CMD ["sh", "-c", "echo \"Running $APP_NAME in $APP_ENV mode\""]
```

---

## 4. Line-by-Line Explanation

**LINE 1:**
```dockerfile
FROM alpine:3.20
```
- **What is it?** Sets the base image to Alpine Linux 3.20.
- **Why do we need it?** Provides the minimal Linux shell (`sh`) and environment needed to run our commands.

**LINE 2:**
```dockerfile
ENV APP_NAME="Docker Learner"
```
- **What is it?** `ENV` sets an environment variable inside the image.
- **Why do we need it?** Environment variables let you configure an application without changing its code.
- **What does it do?** Defines `APP_NAME` with the default value `"Docker Learner"`. Quotes are used because the value contains a space.

**LINE 3:**
```dockerfile
ENV APP_ENV="development"
```
- **What is it?** Sets a second environment variable, `APP_ENV`, to `"development"`.
- **Why do we need it?** Applications often behave differently in `development` versus `production` (for example, showing detailed logs in development).
- **What does it do?** Stores `APP_ENV=development` in the image so it is available both during the rest of the build and when containers run.

**LINE 4:**
```dockerfile
RUN echo "Building image for: $APP_NAME ($APP_ENV)"
```
- **What is it?** Prints the values of `$APP_NAME` and `$APP_ENV` during the image build.
- **Why do we need it?** Demonstrates that `ENV` variables are immediately available to subsequent `RUN` instructions.
- **What does it do?** Uses shell form (`RUN echo ...`) so the shell expands `$APP_NAME` and `$APP_ENV` into their values during `docker build`.

**LINE 5:**
```dockerfile
CMD ["sh", "-c", "echo \"Running $APP_NAME in $APP_ENV mode\""]
```
- **What is it?** Prints a startup message using `$APP_NAME` and `$APP_ENV` when the container runs.
- **Why `sh -c`?** Remember from Lesson 01 that exec form (`["echo", "$APP_NAME"]`) does **not** invoke a shell, so `$APP_NAME` would print literally as `$APP_NAME`. Wrapping it in `["sh", "-c", "..."]` starts a shell that expands the variables.

---

## 5. Explanation of Every New Docker Keyword

| Keyword | Purpose | Available at Build Time? | Available at Run Time? |
| :--- | :--- | :--- | :--- |
| `ENV` | Sets persistent environment variables in the image and running containers. | Yes | Yes |
| `ARG` *(comparison)* | Defines build-time-only variables passed with `--build-arg`. | Yes | **No** (unless copied to `ENV`) |

### `ENV` vs `ARG` in Simple Terms

- Use **`ARG`** for values needed **only while building** the image (such as a software version number to download: `ARG NODE_VERSION=20`). Once the image is built, `ARG` values disappear.
- Use **`ENV`** for configuration values your **running application needs** (such as `APP_ENV=production` or `PORT=5000`). You can also override `ENV` values at runtime with `docker run -e`.

---

## 6. Folder Structure

```text
04-environment-variables/
├── Dockerfile
└── README.md
```

---

## 7. Step-by-Step Execution

Navigate into the lesson directory:

```bash
cd 04-environment-variables
```

---

## 8. Docker Build Command

Build the image (use `--progress=plain` if you want to see the `RUN echo` output clearly during the build):

```bash
docker build --progress=plain -t env-demo .
```

---

## 9. Docker Run Command

Run with the default environment variables:

```bash
docker run --rm env-demo
```

Now override `APP_ENV` at runtime using `-e`:

```bash
docker run --rm -e APP_ENV=production env-demo
```

You can also override multiple variables at once:

```bash
docker run --rm -e APP_NAME="My Store" -e APP_ENV=staging env-demo
```

---

## 10. Expected Output

With default values:

```text
Running Docker Learner in development mode
```

With `-e APP_ENV=production`:

```text
Running Docker Learner in production mode
```

With `-e APP_NAME="My Store" -e APP_ENV=staging`:

```text
Running My Store in staging mode
```

---

## 11. How Docker Executes the Instructions Internally

1. **Image config:** Each `ENV` instruction updates the image's environment metadata.
2. **Build time:** When `RUN` executes, Docker injects all `ENV` variables defined above that line into the temporary build container's environment.
3. **Run time:** When you run `docker run`, Docker loads the `ENV` variables from the image metadata, then applies any `-e KEY=VALUE` flags you passed on the command line (overriding matching defaults).

---

## 12. Common Errors and Troubleshooting

| Error | Cause | Solution |
| :--- | :--- | :--- |
| Output prints `$APP_NAME` literally instead of its value | Used `CMD ["echo", "$APP_NAME"]` without a shell. | Use `CMD ["sh", "-c", "echo $APP_NAME"]` or read the variable inside your application code (e.g., `os.environ` in Python). |
| Spaces in `-e` value cause an error | Missing quotes around a value with spaces. | Wrap the value in quotes: `-e APP_NAME="My Store"`. |
| `RUN echo` output is hidden during `docker build` | Modern Docker BuildKit collapses build logs by default. | Add `--progress=plain` to `docker build` to see full `RUN` output. |

---

## 13. Practical Exercise

1. Add a third environment variable `APP_VERSION="1.0.0"` to `Dockerfile`.
2. Update `CMD` so it prints: `Running <APP_NAME> v<APP_VERSION> in <APP_ENV> mode`.
3. Rebuild the image with `docker build -t env-demo .`.
4. Run it once with defaults, and once overriding `APP_VERSION` to `"2.0.0"` using `-e`.
5. Bonus: Do **not** store passwords or API secrets in `ENV` in a `Dockerfile`, because anyone with the image can see them by running `docker inspect env-demo`. Pass secrets at runtime instead.

---

## 14. What We Learned

- `ENV` defines default environment variables that persist in the image and container.
- `-e KEY=VALUE` lets you override `ENV` values when running a container without rebuilding.
- Exec-form `CMD` does not expand `$VAR` unless a shell (`sh -c`) or application code reads it.
- `ARG` is for build-time variables only; `ENV` persists into the running container.

---

## 15. What the Next Lesson Introduces

In [Lesson 05: Port Mapping](../05-port-mapping/README.md), you will build a Python web application, declare its listening port with `EXPOSE`, and connect your computer to the container using `docker run -p`.
