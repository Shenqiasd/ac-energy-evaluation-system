# Multi-stage build for FastAPI backend with PaddleOCR
FROM python:3.12 as builder

WORKDIR /app

# Install poetry
RUN pip install poetry

# Configure poetry to create virtualenv in project
RUN poetry config virtualenvs.in-project true

# Copy dependency files
COPY pyproject.toml poetry.lock* ./

# Install dependencies
RUN poetry install --no-root --no-dev

# Final stage
FROM python:3.12-slim

WORKDIR /app

# Install system dependencies for PostgreSQL client library
RUN apt-get update -y && \
    apt-get install -y libpq5 && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Copy virtual environment from builder
COPY --from=builder /app/.venv .venv/

# Copy application code
COPY . .

# Pre-warm PaddleOCR models to avoid slow first request
# This downloads and caches the models during build time
RUN .venv/bin/python -c "from paddleocr import PaddleOCR; print('Pre-warming PaddleOCR models...'); ocr = PaddleOCR(use_angle_cls=True, lang='ch'); print('PaddleOCR models loaded successfully')" || echo "Warning: PaddleOCR pre-warming failed, models will be downloaded on first use"

# Expose port (Render will set PORT env var)
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD .venv/bin/python -c "import requests; requests.get('http://localhost:8000/healthz')"

# Start command - bind to PORT from Render
CMD .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1
