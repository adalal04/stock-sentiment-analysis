FROM python:3.11-slim
WORKDIR /app
COPY apps/worker/pyproject.toml /app/pyproject.toml
COPY apps/worker/app /app/app
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir .
ENV PYTHONPATH=/app
CMD ["celery", "-A", "app.celery_app", "worker", "--loglevel=INFO"]
