FROM python:3.11-slim
WORKDIR /app
COPY apps/api/pyproject.toml /app/pyproject.toml
COPY apps/api/alembic.ini /app/alembic.ini
COPY apps/api/app /app/app
COPY scripts /app/scripts
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir .
ENV PYTHONPATH=/app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
