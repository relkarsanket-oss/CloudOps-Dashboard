
# CloudOps Dashboard - Backend Dockerfile

FROM python:3.11-slim

# Python runtime settings
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOME=/home/app

# Create dedicated non-root application user
RUN groupadd --gid 10001 app && \
    useradd --uid 10001 \
    --gid 10001 \
    --create-home \
    --home-dir /home/app \
    --shell /usr/sbin/nologin app

# Project root inside container
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Preserve the existing Python package structure
COPY backend/__init__.py ./backend/__init__.py
COPY backend/app/ ./backend/app/
COPY backend/aws/ ./backend/aws/

# FastAPI application port
EXPOSE 8000

# Container health monitoring
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"]

# Run application without root privileges
USER 10001:10001

# Start FastAPI
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
