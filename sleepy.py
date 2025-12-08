#!/usr/bin/env python3
"""
Sleepy - Simple Activity Monitor for Server Auto-Shutdown
"""
import time
import os
import sys
import requests
import socket
import subprocess
from datetime import datetime

VERSION = "2.0.0"
IDLE_TIMEOUT = 1800  # 30 minutes grace period at startup
CHECK_INTERVAL = 60  # Check every minute
WEBHOOK_URL = os.getenv('SHUTDOWN_WEBHOOK_URL', '')

# Track start time for the 30-minute grace period
START_TIME = time.time()

def get_uptime():
    return time.time() - START_TIME

def log(message):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{timestamp}] {message}", flush=True)

def parse_services():
    """
    Parse service checks from environment variables
    Format: SERVICE_<NAME>=type,target
    """
    services = {}
    for key, value in os.environ.items():
        if key.startswith('SERVICE_'):
            name = key[8:].upper()
            parts = value.split(',')
            if len(parts) >= 2:
                services[name] = {
                    'type': parts[0].strip().lower(),
                    'target': parts[1].strip()
                }
    return services

def check_http(url):
    try:
        response = requests.get(url, timeout=5)
        return response.status_code == 200
    except:
        return False

def check_docker(container_name):
    try:
        # Check if container is running
        cmd = ['docker', 'inspect', '-f', '{{.State.Running}}', container_name]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        return result.stdout.strip() == 'true'
    except:
        return False

def check_tcp(target):
    try:
        # target format: host:port
        host, port = target.split(':')
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex((host, int(port)))
        sock.close()
        return result == 0
    except:
        return False

def trigger_shutdown():
    if not WEBHOOK_URL:
        log("⚠️  Shutdown condition met, but no webhook URL configured.")
        return

    log("💤 Triggering shutdown...")
    try:
        requests.post(WEBHOOK_URL, timeout=10)
    except Exception as e:
        log(f"❌ Failed to trigger shutdown: {e}")

def main():
    log(f"Sleepy v{VERSION} starting up...")
    log(f"Grace period: {IDLE_TIMEOUT}s")
    
    services = parse_services()
    if not services:
        log("❌ No services configured! Set SERVICE_<NAME> environment variables.")
        sys.exit(1)
        
    log(f"Monitoring {len(services)} services:")
    for name, config in services.items():
        log(f"  - {name}: {config['type']} -> {config['target']}")

    while True:
        try:
            active_services = 0
            total_services = len(services)
            
            log("--- Checking Status ---")
            
            for name, config in services.items():
                is_up = False
                if config['type'] == 'http':
                    is_up = check_http(config['target'])
                elif config['type'] == 'docker':
                    is_up = check_docker(config['target'])
                elif config['type'] == 'tcp':
                    is_up = check_tcp(config['target'])
                
                status_icon = "✅ UP" if is_up else "🔻 DOWN"
                log(f"{name:<15} {status_icon}")
                
                if is_up:
                    active_services += 1

            uptime = get_uptime()
            log(f"Summary: {active_services}/{total_services} services UP. Uptime: {int(uptime)}s")

            if active_services == 0:
                if uptime > IDLE_TIMEOUT:
                    log("All services are DOWN and grace period expired. Shutting down.")
                    trigger_shutdown()
                    # Sleep a long time to prevent spamming if shutdown fails/takes time
                    time.sleep(300)
                else:
                    remaining = IDLE_TIMEOUT - uptime
                    log(f"All services DOWN. Waiting for grace period ({int(remaining)}s remaining).")
            
        except Exception as e:
            log(f"Error in monitoring loop: {e}")

        time.sleep(CHECK_INTERVAL)

if __name__ == '__main__':
    main()
