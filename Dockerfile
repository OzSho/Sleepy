FROM python:3.11-slim

WORKDIR /app

# Install required system packages
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    iproute2 \
    curl \
    docker.io \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --no-cache-dir requests

COPY sleepy.py .

# Create data directory for state persistence
RUN mkdir -p /data

CMD ["python", "-u", "sleepy.py"]
