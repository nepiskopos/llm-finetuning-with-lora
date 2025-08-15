# Simplified Dockerfile for LLM API
# Supports both CPU and GPU variants via build arguments

ARG TARGET=cpu

# Use appropriate base image based on target
FROM python:3.11-slim-bookworm AS base-cpu
FROM superlinear/python-gpu:3.11-cuda11.8 AS base-gpu
FROM base-${TARGET} AS base

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Create app user
RUN useradd -m -s /bin/bash app && \
    mkdir -p /home/app/.cache/huggingface && \
    chown -R app:app /home/app

USER app
WORKDIR /home/app

# Conditional operations based on TARGET
RUN if [ "$TARGET" == "gpu" ]; then \
        echo "Installing GPU-specific dependencies..." && \
        pip install torch --index-url https://download.pytorch.org/whl/cu118; \
    else \
        echo "Installing CPU-specific dependencies..." && \
        pip install torch --index-url https://download.pytorch.org/whl/cpu; \
    fi

# Copy requirements and install dependencies
COPY --chown=app:app ./config/requirements-${TARGET:-cpu}.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY --chown=app:app ./app/main.py ./

# Create model directories
RUN mkdir -p ./adapters ./base

EXPOSE 8000

# Simple health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8000/health', timeout=5)" || exit 1

ENTRYPOINT ["python", "main.py"]
