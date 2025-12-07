# Sleepy - Generic Activity Monitor for Auto-Shutdown

Monitor service activity and automatically shutdown servers when idle.

## Features

- 🔍 **Generic monitoring** - HTTP, Docker logs, TCP connections
- 🐳 **Containerized** - Deploy anywhere with Docker
- ⚙️ **Configurable** - All settings via environment variables
- 🔌 **Plug-and-play** - Add services with one line
- 💾 **Persistent state** - Survives container restarts
- 🏡 **Home Assistant integration** - Webhook-based shutdown triggers

## Quick Start

### AI Server
```bash
docker run -d \
  --name sleepy \
  --network host \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v ./data:/data \
  -e IDLE_TIMEOUT=1800 \
  -e CHECK_INTERVAL=300 \
  -e SHUTDOWN_WEBHOOK_URL=http://192.168.31.11:8123/api/webhook/shutdown_ai_idle \
  -e SERVICE_JELLYFIN=http_requests,http://localhost:8096/Sessions \
  -e SERVICE_OLLAMA=docker_logs,ollama,POST,5m \
  git.skserver.giize.com/oz/sleepy:latest
```

### Using Docker Compose
See `compose-ai.yaml` and `compose-nas.yaml` for complete examples.

## Configuration

### Service Check Types

#### 1. HTTP Requests
```bash
SERVICE_NAME=http_requests,url[,json_key]
```
Example: `SERVICE_JELLYFIN=http_requests,http://localhost:8096/Sessions`

#### 2. Docker Logs
```bash
SERVICE_NAME=docker_logs,container_name[,search_term][,time_window]
```
Example: `SERVICE_OLLAMA=docker_logs,ollama,POST,5m`

#### 3. TCP Connections
```bash
SERVICE_NAME=tcp_connections,port
```
Example: `SERVICE_SMB=tcp_connections,445`

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `IDLE_TIMEOUT` | 1800 | Seconds of inactivity before shutdown |
| `CHECK_INTERVAL` | 300 | Seconds between activity checks |
| `SHUTDOWN_WEBHOOK_URL` | - | Home Assistant webhook URL |
| `SERVICE_*` | - | Service check definitions |

## Building

```bash
docker build -t git.skserver.giize.com/oz/sleepy:latest .
docker push git.skserver.giize.com/oz/sleepy:latest
```

## Documentation

See `ACTIVITY_MONITOR_GUIDE.md` for detailed setup instructions.

## License

MIT
