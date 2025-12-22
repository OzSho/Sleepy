# Sleepy & Wakey - Server Power Management

Automated power management system for home-lab servers. Wake servers on-demand and automatically shut them down when idle.

## Repository Structure

```
sleepy/
├── README.md              # This file
├── sleepy/                # Activity monitor (runs on remote servers)
│   ├── sleepy.py          # Main monitoring script
│   ├── Dockerfile         # Builds git.skserver.giize.com/oz/sleepy
│   ├── compose-ai.yaml    # Deploy to AI server
│   └── compose-nas.yaml   # Deploy to NAS
└── wakey/                 # Wake-on-LAN service (runs on main server)
    ├── wakey.py           # Flask web service
    ├── Dockerfile         # Builds git.skserver.giize.com/oz/wakey
    ├── compose.yaml       # Deploy to main server
    └── templates/         # HTML splash pages
```

## Components

### 🛌 Sleepy - Activity Monitor
**Image:** `git.skserver.giize.com/oz/sleepy:latest`  
**Runs on:** Remote servers (AI server, NAS)

Monitors service activity and triggers server shutdown when all services idle.

**Features:**
- HTTP endpoint monitoring (API responses)
- Docker logs monitoring (search patterns)  
- TCP connection monitoring (port activity)
- Configurable via environment variables
- Home Assistant webhook integration

### ⏰ Wakey - Wake-on-LAN Service
**Image:** `git.skserver.giize.com/oz/wakey:latest`  
**Runs on:** Always-on main server

Web service to wake sleeping servers and check status.

**Features:**
- Triggers Home Assistant WOL webhooks
- Server status checking
- Splash page with countdown
- Auto-redirect when online
- Per-server configuration

## Building & Pushing Images

```bash
# Build and push sleepy
cd sleepy/
docker build -t git.skserver.giize.com/oz/sleepy:v1.x -t git.skserver.giize.com/oz/sleepy:latest .
docker push git.skserver.giize.com/oz/sleepy:v1.x
docker push git.skserver.giize.com/oz/sleepy:latest

# Build and push wakey
cd wakey/
docker build -t git.skserver.giize.com/oz/wakey:v1.x -t git.skserver.giize.com/oz/wakey:latest .
docker push git.skserver.giize.com/oz/wakey:v1.x
docker push git.skserver.giize.com/oz/wakey:latest
```

## Deployment

### Sleepy (on AI Server/NAS)
```bash
cd sleepy/
docker compose -f compose-ai.yaml up -d    # For AI server
docker compose -f compose-nas.yaml up -d   # For NAS
```

### Wakey (on Main Server)
```bash
cd wakey/
docker compose up -d
```

## How It Works

```
User Access → Wakey (splash) → Wake Server → Sleepy Monitors → Auto Shutdown
```

1. User tries to access service (e.g., Jellyfin)
2. **Wakey** detects server offline, shows splash page
3. **Wakey** triggers Home Assistant WOL webhook
4. Server boots, **Sleepy** starts monitoring
5. **Wakey** redirects user when server online
6. **Sleepy** tracks service activity
7. When idle timeout reached → **Sleepy** triggers shutdown webhook
8. Server powers off

## Configuration

### Sleepy Environment Variables
```yaml
IDLE_TIMEOUT: 1800                    # Seconds before shutdown
CHECK_INTERVAL: 60                    # Check frequency
SHUTDOWN_WEBHOOK_URL: http://...      # HA webhook
SERVICE_<NAME>: type,target,params... # Service checks
```

### Wakey Environment Variables
```yaml
SERVER_<NAME>: webhook_url,target_url,check_ip,check_port,wait_time
```

## Version History

**Sleepy:**
- v1.4: Timer resets on container start
- v1.3: Enhanced HTTP debugging
- v1.2: Fixed Jellyfin IP checks
- v1.1: Docker CLI installation fix

**Wakey:**
- v1.1: Added HTML templates
- v1.0: Initial standalone release
