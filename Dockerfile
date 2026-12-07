
# CloudOps Dashboard - Backend Dockerfile

FROM python:3.11-slim

# Python runtime settings
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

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

# Start FastAPI using the existing application entry point
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
