# Generic Activity Monitor - Deployment Guide

## Overview
Containerized activity monitoring for automatic server shutdown when services are idle.

## How It Works
1. Monitor multiple services for activity
2. Reset idle timer when any activity detected
3. Trigger shutdown webhook when all services idle for configured time
4. Home Assistant receives webhook and shuts down server

## Service Check Types

### 1. HTTP Requests
Checks HTTP endpoint (API, health check, etc.)

**Format:** `SERVICE_NAME=http_requests,url[,json_key]`

**Examples:**
```yaml
# Check if Jellyfin has active sessions (array not empty)
- SERVICE_JELLYFIN=http_requests,http://localhost:8096/Sessions

# Check specific JSON key value
- SERVICE_IMMICH=http_requests,http://localhost:3001/api/stats,activeUsers
```

### 2. Docker Logs
Checks container logs for search term in recent time window

**Format:** `SERVICE_NAME=docker_logs,container_name[,search_term][,time_window]`

**Examples:**
```yaml
# Check for POST requests in Ollama logs (last 5 minutes)
- SERVICE_OLLAMA=docker_logs,ollama,POST,5m

# Check for any activity (last 10 minutes)
- SERVICE_APP=docker_logs,myapp,,10m
```

### 3. TCP Connections
Checks if port has active TCP connections

**Format:** `SERVICE_NAME=tcp_connections,port`

**Examples:**
```yaml
# Check SMB connections
- SERVICE_SMB=tcp_connections,445

# Check SSH connections
- SERVICE_SSH=tcp_connections,22
```

## Deployment

### AI Server (192.168.31.12)

```bash
# Copy files to AI server
cd /opt/containers/sleepy
scp activity-monitor.py Dockerfile compose-ai.yaml oz@192.168.31.12:~/sleepy/

# SSH to server
ssh oz@192.168.31.12
cd ~/sleepy

# Build and start using compose-ai.yaml
docker compose -f compose-ai.yaml up -d

# View logs
docker logs -f activity-monitor
```

### NAS Server (192.168.31.54)

```bash
# Copy files to NAS
cd /opt/containers/sleepy
scp activity-monitor.py Dockerfile compose-nas.yaml root@192.168.31.54:/mnt/pool/docker/sleepy/

# SSH to NAS
ssh root@192.168.31.54
cd /mnt/pool/docker/sleepy

# Build and start using compose-nas.yaml
docker compose -f compose-nas.yaml up -d

# View logs
docker logs -f activity-monitor
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `IDLE_TIMEOUT` | 1800 | Seconds of inactivity before shutdown (30min) |
| `CHECK_INTERVAL` | 300 | Seconds between activity checks (5min) |
| `SHUTDOWN_WEBHOOK_URL` | - | Home Assistant webhook URL |

### Adding/Removing Services

Simply add or remove `SERVICE_*` environment variables in compose file:

```yaml
environment:
  # Add new service
  - SERVICE_PLEX=http_requests,http://localhost:32400/status/sessions
  
  # Remove service - just comment out or delete the line
  # - SERVICE_OLLAMA=docker_logs,ollama,POST,5m
```

Then restart: `docker compose up -d`

## Home Assistant Integration

Add to `/config/configuration.yaml`:

```yaml
automation:
  - id: shutdown_ai_when_idle
    alias: "Shutdown AI Server When Idle"
    trigger:
      - platform: webhook
        webhook_id: "shutdown_ai_idle"
    condition:
      - condition: state
        entity_id: binary_sensor.ai_server_online
        state: 'on'
    action:
      - service: notify.persistent_notification
        data:
          title: "AI Server Auto-Shutdown"
          message: "AI Server will shutdown in 5 minutes due to inactivity"
      - delay:
          minutes: 5
      - service: switch.turn_off
        target:
          entity_id: switch.ai_server
    mode: single

  - id: shutdown_nas_when_idle
    alias: "Shutdown NAS When Idle"
    trigger:
      - platform: webhook
        webhook_id: "shutdown_nas_idle"
    condition:
      - condition: state
        entity_id: binary_sensor.nas_server_online
        state: 'on'
    action:
      - service: notify.persistent_notification
        data:
          title: "NAS Auto-Shutdown"
          message: "NAS will shutdown in 5 minutes due to inactivity"
      - delay:
          minutes: 5
      - service: switch.turn_off
        target:
          entity_id: switch.nas_server
    mode: single
```

## Monitoring

### Check Status
```bash
# View live logs
docker logs -f activity-monitor

# Check last activity time
cat ~/activity-monitor/data/last_activity.txt
date -d @$(cat ~/activity-monitor/data/last_activity.txt)
```

### Trigger Manual Test
```bash
# Trigger webhook manually (without waiting)
curl -X POST http://192.168.31.11:8123/api/webhook/shutdown_ai_idle
```

## Troubleshooting

### Container won't start
```bash
# Check logs
docker logs activity-monitor

# Verify Docker socket access
docker exec activity-monitor ls -l /var/run/docker.sock
```

### Services not being detected
```bash
# Test HTTP endpoint manually
curl http://localhost:8096/Sessions

# Check Docker logs manually
docker logs ollama --since 5m

# Verify container names
docker ps --format "{{.Names}}"
```

### Webhook not triggering
- Verify webhook URL is correct
- Check Home Assistant is accessible from server
- Test with curl: `curl -X POST <webhook_url>`

## Complete System Flow

1. **User accesses Jellyfin** → Traefik → WOL Splash (if offline) → Wakes AI server
2. **AI server boots** → Services start
3. **Activity monitor** checks every 5 minutes:
   - Jellyfin active sessions: 0
   - Ollama recent requests: 0
   - Open-WebUI activity: 0
4. **After 30min idle** → Triggers HA webhook
5. **Home Assistant** waits 5min grace period → Shuts down AI server
6. **Next access** → Cycle repeats

## Benefits

✅ Generic - works with any service type  
✅ Containerized - easy deployment  
✅ Configurable via environment variables  
✅ No code changes needed to add services  
✅ Persistent state across restarts  
✅ Detailed logging  
✅ Integrates with existing WOL system
