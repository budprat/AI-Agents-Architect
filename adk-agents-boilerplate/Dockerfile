# Multi-stage build for efficiency
FROM python:3.10-slim as builder

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files
COPY requirements*.txt ./
COPY pyproject.toml poetry.lock* ./
COPY setup.py ./

# Install dependencies
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install -e .

# Final stage
FROM python:3.10-slim

# Labels for metadata
LABEL maintainer="ADK Agents Team"
LABEL version="1.0.0"
LABEL description="ADK Agents Boilerplate with Google ADK integration"

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN groupadd -r adkuser && useradd -r -g adkuser adkuser

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY --chown=adkuser:adkuser . .

# Create necessary directories
RUN mkdir -p /app/logs /app/state /app/metrics && \
    chown -R adkuser:adkuser /app/logs /app/state /app/metrics

# Environment variables
ENV PYTHONPATH=/app
ENV LOG_LEVEL=INFO
ENV STATE_BACKEND=file
ENV STATE_FILE_PATH=/app/state

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:${PORT:-8000}/health || exit 1

# Switch to non-root user
USER adkuser

# Expose ports
# 8000: ADK API Server
# 8001-8010: Individual agent services
# 8501: Streamlit UI
# 8502: Multi-agent UI
EXPOSE 8000-8010 8501-8502

# Default command (can be overridden)
CMD ["python", "scripts/run_adk_api_server.py"]