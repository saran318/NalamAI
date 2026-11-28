FROM python:3.11-slim

# Create non-root user
RUN useradd -m nalamai

# Set working directory
WORKDIR /app

# Install system dependencies (slim image needs these for pip)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install gunicorn first
RUN pip install --no-cache-dir gunicorn

# Copy requirements from both packages
COPY backend/requirements.txt ./backend/requirements.txt
COPY data_pipeline/requirements.txt ./data_pipeline/requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r backend/requirements.txt -r data_pipeline/requirements.txt

# Copy backend and data_pipeline cleanly
COPY backend ./backend
COPY data_pipeline ./data_pipeline

# Set PYTHONPATH and working directory
ENV PYTHONPATH=/app
ENV HF_HOME=/home/nalamai/.cache/huggingface
WORKDIR /app/backend

# Ensure data directories exist and are owned by nalamai:nalamai
RUN mkdir -p /app/data_pipeline/data/chroma_store /home/nalamai/.cache/huggingface && \
    chown -R nalamai:nalamai /app /home/nalamai/.cache/huggingface

# Switch to non-root user
USER nalamai

# Expose the application port
EXPOSE 5000

# Run with gunicorn: 1 worker + 4 threads keeps SentenceTransformer + embedded ChromaDB loaded once
# timeout 120 allows long-running model inference
# Shell form so Northflank dynamic $PORT is respected; defaults to 5000 if unset
CMD ["sh", "-c", "exec gunicorn -w 1 --threads 4 -b 0.0.0.0:${PORT:-5000} --timeout 120 run:app"]

# HEALTHCHECK: verify the /health endpoint is responsive using Python urllib so no curl dependency needed
# Uses ${PORT:-5000} so Northflank can override via env var; falls back to 5000 locally
HEALTHCHECK --interval=30s --timeout=5s --start-period=90s --retries=3 \
  CMD python3 -c "import os, urllib.request; port = os.environ.get('PORT', '5000'); urllib.request.urlopen(f'http://localhost:{port}/health').read()"