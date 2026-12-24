FROM python:3.12-alpine
RUN addgroup -S appgroup && adduser -S appuser -G appgroup
WORKDIR /app
COPY --chown=appuser:appgroup app.py .
RUN chown -R appuser:appgroup /app
USER appuser
CMD ["python", "app.py"]
