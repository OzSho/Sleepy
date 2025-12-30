# Sleepy Deployment Guide

This guide provides detailed instructions for deploying Sleepy and Wakey in your homelab environment.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Architecture Overview](#architecture-overview)
- [Deploying Sleepy](#deploying-sleepy)
- [Deploying Wakey](#deploying-wakey)
- [Home Assistant Integration](#home-assistant-integration)
- [Reverse Proxy Setup](#reverse-proxy-setup)
- [Monitoring & Troubleshooting](#monitoring--troubleshooting)

## Prerequisites

Before deploying, ensure you have:

- Docker and Docker Compose installed on all servers
- Home Assistant with webhook and Wake-on-LAN integrations
- Network access between servers
- (Optional) Reverse proxy for external access to Wakey

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Your Network                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   ┌──────────────────┐                                          │
│   │  Always-On Host  │                                          │
│   │  ┌────────────┐  │         ┌───────────────────────────┐    │
│   │  │   Wakey    │  │◄────────│  User/Service Request     │    │
│   │  │  (Flask)   │  │         └───────────────────────────┘    │
│   │  └─────┬──────┘  │                                          │
│   │        │         │                                          │
│   │  ┌─────▼──────┐  │                                          │
│   │  │   Home     │  │                                          │
│   │  │ Assistant  │  │                                          │
│   │  └─────┬──────┘  │                                          │
│   └────────┼─────────┘                                          │
│            │ WOL Magic Packet                                    │
│            │ or Shutdown Webhook                                 │
│            ▼                                                     │
│   ┌──────────────────┐        ┌──────────────────┐              │
│   │  Remote Server   │        │  Remote Server   │              │
│   │  ┌────────────┐  │        │  ┌────────────┐  │              │
│   │  │   Sleepy   │  │        │  │   Sleepy   │  │              │
│   │  │ (Monitor)  │  │        │  │ (Monitor)  │  │              │
│   │  └────────────┘  │        │  └────────────┘  │              │
│   │  ┌────────────┐  │        │  ┌────────────┐  │              │
│   │  │  Services  │  │        │  │  Services  │  │              │
│   │  │ (Jellyfin) │  │        │  │ (Immich)   │  │              │
│   │  └────────────┘  │        │  └────────────┘  │              │
│   └──────────────────┘        └──────────────────┘              │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Deploying Sleepy

Sleepy runs on each server you want to monitor and auto-shutdown.

### Step 1: Create Configuration

```bash
# On the remote server
mkdir -p /opt/sleepy/data
cd /opt/sleepy

# Copy example configuration
curl -O https://raw.githubusercontent.com/OzSho/sleepy/main/examples/sleepy/compose.example.yaml
mv compose.example.yaml compose.yaml
```

### Step 2: Configure Services

Edit `compose.yaml` and configure:

```yaml
environment:
  # How long to wait before shutdown (seconds)
  - IDLE_TIMEOUT=1800  # 30 minutes
  
  # How often to check (seconds)
  - CHECK_INTERVAL=60  # Every minute
  
  # Where to send shutdown signal
  - SHUTDOWN_WEBHOOK_URL=http://YOUR_HA_IP:8123/api/webhook/shutdown_server
  
  # Services to monitor
  - SERVICE_JELLYFIN=docker,jellyfin
  - SERVICE_PLEX=docker,plex
```

### Step 3: Deploy

```bash
docker compose up -d
docker logs -f sleepy
```

### Service Check Types

#### Docker Container Check
Monitors if a container is running:
```yaml
- SERVICE_NAME=docker,container_name
```

#### HTTP Endpoint Check
Checks if URL returns HTTP 200:
```yaml
- SERVICE_NAME=http,http://localhost:8096/health
```

#### TCP Port Check
Checks if a port is accepting connections:
```yaml
- SERVICE_NAME=tcp,localhost:445
```

## Deploying Wakey

Wakey runs on your always-on server (same host as Home Assistant ideally).

### Step 1: Create Configuration

```bash
mkdir -p /opt/wakey
cd /opt/wakey

curl -O https://raw.githubusercontent.com/OzSho/sleepy/main/examples/wakey/compose.example.yaml
mv compose.example.yaml compose.yaml
```

### Step 2: Configure Servers

Edit `compose.yaml`:

```yaml
environment:
  # Format: webhook_url,target_url,check_ip,check_port,wait_time
  - SERVER_MEDIA=http://HA_IP:8123/api/webhook/wake_media,http://jellyfin.local,10.0.0.10,8096,120
  - SERVER_FILES=http://HA_IP:8123/api/webhook/wake_files,http://files.local,10.0.0.20,443,240
```

### Step 3: Deploy

```bash
docker compose up -d
```

### Access Wakey

- Show confirmation: `http://wakey-host:5000/wake/media`
- Trigger wake: `http://wakey-host:5000/wake/media/trigger`
- Check status: `http://wakey-host:5000/status/media`

## Home Assistant Integration

### Required Integrations

1. **Wake on LAN** - Enable in integrations
2. **Webhook** - Built into Home Assistant

### Example Automations

Create these automations in Home Assistant:

#### Wake Server Automation

```yaml
automation:
  - alias: "Wake Media Server"
    trigger:
      - platform: webhook
        webhook_id: "wake_media"
    action:
      - service: wake_on_lan.send_magic_packet
        data:
          mac: "AA:BB:CC:DD:EE:FF"
```

#### Shutdown Server Automation

```yaml
automation:
  - alias: "Shutdown Media Server When Idle"
    trigger:
      - platform: webhook
        webhook_id: "shutdown_media"
    action:
      - service: notify.persistent_notification
        data:
          title: "Server Shutdown"
          message: "Media server shutting down in 5 minutes"
      - delay: "00:05:00"
      - service: switch.turn_off
        target:
          entity_id: switch.media_server_power
```

See `examples/homeassistant/automations.example.yaml` for complete examples.

## Reverse Proxy Setup

### Traefik

Add labels to Wakey compose:

```yaml
labels:
  - "traefik.enable=true"
  - "traefik.http.routers.wakey.rule=Host(`wake.example.com`)"
  - "traefik.http.routers.wakey.entrypoints=websecure"
  - "traefik.http.routers.wakey.tls.certresolver=letsencrypt"
  - "traefik.http.services.wakey.loadbalancer.server.port=5000"
```

### nginx

```nginx
server {
    listen 443 ssl;
    server_name wake.example.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Monitoring & Troubleshooting

### View Logs

```bash
# Sleepy logs
docker logs -f sleepy

# Wakey logs
docker logs -f wakey
```

### Common Issues

#### Services Not Being Detected

```bash
# Test HTTP endpoint
curl -v http://localhost:8096/health

# Check Docker container
docker ps --format "{{.Names}}"

# Test TCP port
nc -zv localhost 8096
```

#### Webhook Not Triggering

```bash
# Test webhook directly
curl -X POST http://YOUR_HA_IP:8123/api/webhook/YOUR_WEBHOOK_ID

# Check Home Assistant logs
docker logs homeassistant | grep webhook
```

#### Server Not Waking

1. Verify WoL is enabled in BIOS
2. Check MAC address is correct
3. Test WoL manually:
   ```bash
   wakeonlan AA:BB:CC:DD:EE:FF
   ```

### Health Checks

```bash
# Check Sleepy status
docker exec sleepy ps aux

# Check Wakey endpoints
curl http://localhost:5000/servers
curl http://localhost:5000/status/media
```
