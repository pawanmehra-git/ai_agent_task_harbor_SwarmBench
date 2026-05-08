FROM python:3.11-slim

WORKDIR /workspace

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python data analysis libraries
RUN pip install --no-cache-dir \
    pandas==2.2.0 \
    numpy==1.26.3 \
    openpyxl==3.1.2

# Create necessary directories
RUN mkdir -p /logs/agent /logs/verifier /input_artifacts

# Set Python to unbuffered mode for better logging
ENV PYTHONUNBUFFERED=1
