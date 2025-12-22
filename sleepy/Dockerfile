FROM python:3.11-slim

WORKDIR /app

# Install required system packages including Docker CLI
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    iproute2 \
    curl \
    ca-certificates \
    && install -m 0755 -d /etc/apt/keyrings \
    && curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc \
    && chmod a+r /etc/apt/keyrings/docker.asc \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian bookworm stable" > /etc/apt/sources.list.d/docker.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends docker-ce-cli \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --no-cache-dir requests

COPY sleepy.py .

# Create data directory for state persistence
RUN mkdir -p /data

CMD ["python", "-u", "sleepy.py"]
