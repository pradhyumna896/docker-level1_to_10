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
