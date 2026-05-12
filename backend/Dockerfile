FROM python:3.11-slim

WORKDIR /app

# System deps
RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install uv for fast dependency resolution
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy dependency manifest first (for layer caching)
COPY pyproject.toml /app/pyproject.toml

# Install dependencies
RUN uv pip install --system -e .

# Copy application source
COPY app /app/app
COPY scripts /app/scripts
COPY alembic.ini /app/alembic.ini

# Ensure scripts are executable
RUN chmod +x scripts/*.sh

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
