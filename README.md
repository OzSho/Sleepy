# Sleepy

> 🛌 Automated server power management for homelabs — wake servers on demand, shut them down when idle.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)

Sleepy is an open-source infrastructure automation project designed to reduce power consumption and costs in homelab environments. It consists of two complementary services that work together to manage server power states intelligently.

## Features

- 🔍 **Smart Activity Monitoring** — Track Docker containers, HTTP endpoints, and TCP connections
- ⚡ **Automatic Shutdown** — Power off servers when all monitored services are idle
- 🌅 **On-Demand Wake** — Beautiful splash pages with countdown timers for waking sleeping servers
- 🏠 **Home Assistant Integration** — Webhook-based communication for seamless automation
- 🐳 **Containerized** — Easy deployment with Docker and Docker Compose
- ⚙️ **Flexible Configuration** — All settings via environment variables

## Components

### 🛌 Sleepy (Activity Monitor)

Runs on each server you want to auto-shutdown. Monitors service activity and triggers shutdown webhooks when all services have been idle for a configurable timeout.

**Monitoring capabilities:**
- Docker container status
- HTTP endpoint availability
- TCP port connections

### ⏰ Wakey (Wake Service)

Runs on your always-on server. Provides a web interface to wake sleeping servers and check their status.

**Features:**
- User-friendly splash pages
- Server status checking with auto-redirect
- Wake-on-LAN via Home Assistant webhooks

## Quick Start

### Sleepy (on servers to manage)

```bash
docker run -d \
  --name sleepy \
  --network host \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -e IDLE_TIMEOUT=1800 \
  -e CHECK_INTERVAL=60 \
  -e SHUTDOWN_WEBHOOK_URL=http://YOUR_HA_IP:8123/api/webhook/shutdown_server \
  -e SERVICE_JELLYFIN=docker,jellyfin \
  -e SERVICE_PLEX=docker,plex \
  ghcr.io/ozsho/sleepy:latest
```

### Wakey (on always-on server)

```bash
docker run -d \
  --name wakey \
  -p 5000:5000 \
  -e SERVER_MEDIA=http://HA_IP:8123/api/webhook/wake_media,http://jellyfin.local,10.0.0.10,8096,120 \
  ghcr.io/ozsho/wakey:latest
```

## How It Works

```

                          User Journey                            │

                                                                  │
  1. User → Wakey         "Is Jellyfin online?"                  │
                                                                  │
  2. Wakey → User         "Server is sleeping. Wake it?"         │
     (Splash Page)                                               │
                                                                  │
  3. User → Wakey         "Yes, wake it up!"                     │
                                                                  │
  4. Wakey → Home         "Send WoL packet"                      │
     Assistant                                                   │
                                                                  │
  5. Server boots, Sleepy starts monitoring                       │
                                                                  │
  6. Wakey → "Redirecting to Jellyfin..."         User           
                                                                  │
  7. [Time passes, user finishes watching]                       │
                                                                  │
  8. Sleepy detects       "No activity for 30 minutes"           │
     idle state                                                  │
                                                                  │
  9. Sleepy → Home        "Shutdown this server"                 │
     Assistant                                                   │
                                                                  │
 10. Server powers off, saving electricity                        │
                                                                  │

```

## Configuration

### Sleepy Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `IDLE_TIMEOUT` | `1800` | Seconds of inactivity before shutdown (30 min) |
| `CHECK_INTERVAL` | `60` | Seconds between status checks |
| `SHUTDOWN_WEBHOOK_URL` | — | URL to POST when idle timeout reached |
| `SERVICE_<NAME>` | — | Service check definitions (see below) |

### Service Check Formats

```bash
# Docker container check
SERVICE_JELLYFIN=docker,jellyfin

# HTTP endpoint check
SERVICE_API=http,http://localhost:8080/health

# TCP port check
SERVICE_SMB=tcp,localhost:445
```

### Wakey Environment Variables

```bash
# Format: webhook_url,target_url,check_ip,check_port,wait_time
SERVER_<NAME>=http://ha:8123/api/webhook/wake_x,http://service.local,10.0.0.10,8096,120
```

| Parameter | Description |
|-----------|-------------|
| `webhook_url` | Home Assistant webhook to trigger WoL |
| `target_url` | URL to redirect user after wake |
| `check_ip` | IP to check for server availability |
| `check_port` | Port to check for service availability |
| `wait_time` | Maximum seconds to wait for boot |

## Documentation

- [Deployment Guide](docs/DEPLOYMENT_GUIDE.md) — Detailed setup instructions
- [Home Assistant Examples](examples/homeassistant/) — Automation templates
- [Configuration Examples](examples/) — Docker Compose templates

## Project Structure

```
sleepy/
 sleepy/                # Activity monitor service
 sleepy.py          # Main monitoring script   ├
   └── Dockerfile
 wakey/                 # Wake-on-LAN web service
   ├── wakey.py           # Flask application
   ├── Dockerfile
   └── templates/         # HTML splash pages
 examples/              # Example configurations
   ├── sleepy/
   ├── wakey/
   └── homeassistant/
 docs/                  # Documentation
 LICENSE                # MIT License
 CONTRIBUTING.md        # Contribution guidelines
 README.md              # This file
```

## Building from Source

```bash
# Build Sleepy
cd sleepy/
docker build -t sleepy:latest .

# Build Wakey
cd wakey/
docker build -t wakey:latest .
```

## Security Considerations

- **Network Access**: Sleepy requires access to Docker socket (read-only) and network for webhook calls
- **Webhooks**: Use internal network addresses for Home Assistant webhooks; avoid exposing them externally
- **Credentials**: No credentials are stored; all configuration is via environment variables
- **Docker Socket**: Mounted read-only to minimize security risk

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

Areas where we'd love help:
- Additional service check types (MQTT, gRPC, etc.)
- Prometheus metrics export
- Web UI for monitoring
- CI/CD pipelines
- Documentation improvements

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

**Sleepy is free forever.** Use it, modify it, share it.

## Acknowledgments

Built for the homelab community. Inspired by the need to reduce power consumption without sacrificing convenience.
