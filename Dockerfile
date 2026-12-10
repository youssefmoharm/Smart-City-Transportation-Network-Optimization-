FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    CAIRO_TRANSPORT_DB_PATH=/app/data/cairo_transport.db

WORKDIR /app
COPY requirements.txt .
RUN pip install --prefer-binary -r requirements.txt && useradd --create-home --uid 10001 appuser

COPY api.py congestion_ml_script.py main.py ./
COPY cairo_transport ./cairo_transport
RUN mkdir -p /app/data /app/output && chown -R appuser /app/data /app/output
USER appuser

EXPOSE 8000
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
