#!/usr/bin/env python3
"""
Generic Activity Monitor for Server Auto-Shutdown
Monitors multiple services and triggers shutdown webhook when all are idle
"""
import time
import os
import sys
import requests
from datetime import datetime
import json

# Configuration from environment variables
IDLE_TIMEOUT = int(os.getenv('IDLE_TIMEOUT', '1800'))  # 30 minutes default
CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', '300'))  # 5 minutes default
WEBHOOK_URL = os.getenv('SHUTDOWN_WEBHOOK_URL', '')
LAST_ACTIVITY_FILE = '/data/last_activity.txt'

def parse_services():
    """
    Parse service checks from environment variables
    Format: SERVICE_<NAME>=type,url,threshold
    
    Types:
    - http_requests: Check HTTP endpoint for activity (e.g., Jellyfin sessions)
    - docker_logs: Check Docker container logs for activity
    - tcp_connections: Check if port has active connections
    
    Examples:
    SERVICE_JELLYFIN=http_requests,http://jellyfin:8096/Sessions,0
    SERVICE_OLLAMA=docker_logs,ollama,POST,5m
    SERVICE_IMMICH=http_requests,http://immich:3001/api/server-info/stats,users
    """
    services = {}
    
    for key, value in os.environ.items():
        if key.startswith('SERVICE_'):
            name = key[8:].lower()
            parts = value.split(',')
            
            if len(parts) >= 2:
                services[name] = {
                    'type': parts[0].strip(),
                    'target': parts[1].strip(),
                    'check_params': parts[2:] if len(parts) > 2 else []
                }
    
    return services

def check_http_activity(url, threshold_key=None):
    """Check HTTP endpoint for activity"""
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            
            if threshold_key:
                # Check specific key in response
                value = data.get(threshold_key, 0)
                active = int(value) > 0
            else:
                # Check if response is non-empty array/object
                if isinstance(data, list):
                    active = len(data) > 0
                elif isinstance(data, dict):
                    active = bool(data)
                else:
                    active = False
            
            return active
    except Exception as e:
        print(f"HTTP check failed for {url}: {e}")
        return False

def check_docker_logs(container_name, search_term, time_window='5m'):
    """Check Docker container logs for activity"""
    try:
        import subprocess
        cmd = ['docker', 'logs', container_name, '--since', time_window]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        if search_term:
            count = result.stdout.count(search_term) + result.stderr.count(search_term)
            return count > 0
        else:
            # Just check if there are any logs
            return bool(result.stdout or result.stderr)
    except Exception as e:
        print(f"Docker logs check failed for {container_name}: {e}")
        return False

def check_tcp_connections(port):
    """Check if port has active connections"""
    try:
        import subprocess
        cmd = ['ss', '-tn', f'sport = :{port}']
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        # Count connections (subtract 1 for header line)
        connections = len(result.stdout.strip().split('\n')) - 1
        return connections > 0
    except Exception as e:
        print(f"TCP check failed for port {port}: {e}")
        return False

def check_service_activity(service_config):
    """Check if a service has activity based on its type"""
    service_type = service_config['type']
    target = service_config['target']
    params = service_config['check_params']
    
    if service_type == 'http_requests':
        threshold_key = params[0] if params else None
        return check_http_activity(target, threshold_key)
    
    elif service_type == 'docker_logs':
        search_term = params[0] if params else ''
        time_window = params[1] if len(params) > 1 else '5m'
        return check_docker_logs(target, search_term, time_window)
    
    elif service_type == 'tcp_connections':
        return check_tcp_connections(target)
    
    return False

def get_last_activity_time():
    """Get last activity timestamp from file"""
    try:
        if os.path.exists(LAST_ACTIVITY_FILE):
            with open(LAST_ACTIVITY_FILE, 'r') as f:
                return float(f.read().strip())
    except:
        pass
    return None

def update_last_activity_time():
    """Update last activity timestamp"""
    os.makedirs(os.path.dirname(LAST_ACTIVITY_FILE), exist_ok=True)
    with open(LAST_ACTIVITY_FILE, 'w') as f:
        f.write(str(time.time()))

def trigger_shutdown():
    """Trigger shutdown webhook"""
    if not WEBHOOK_URL:
        print("No webhook URL configured - skipping shutdown trigger")
        return
    
    try:
        response = requests.post(WEBHOOK_URL, timeout=10)
        print(f"Shutdown webhook triggered: {response.status_code}")
    except Exception as e:
        print(f"Failed to trigger shutdown webhook: {e}")

def main():
    services = parse_services()
    
    if not services:
        print("ERROR: No services configured! Use SERVICE_<NAME> environment variables")
        sys.exit(1)
    
    print(f"Activity Monitor started")
    print(f"Monitoring {len(services)} services: {', '.join(services.keys())}")
    print(f"Idle timeout: {IDLE_TIMEOUT}s, Check interval: {CHECK_INTERVAL}s")
    print(f"Webhook URL: {WEBHOOK_URL or 'NOT CONFIGURED'}")
    
    while True:
        try:
            # Check all services
            any_activity = False
            activity_status = {}
            
            for name, config in services.items():
                active = check_service_activity(config)
                activity_status[name] = active
                if active:
                    any_activity = True
            
            # Log status
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            status_str = ', '.join([f"{k}: {'ACTIVE' if v else 'idle'}" for k, v in activity_status.items()])
            print(f"[{timestamp}] {status_str}")
            
            if any_activity:
                # Activity detected - reset timer
                update_last_activity_time()
                print(f"Activity detected - idle timer reset")
            else:
                # No activity - check idle time
                last_activity = get_last_activity_time()
                
                if last_activity:
                    idle_time = time.time() - last_activity
                    print(f"No activity - idle for {int(idle_time)}s / {IDLE_TIMEOUT}s")
                    
                    if idle_time > IDLE_TIMEOUT:
                        print(f"IDLE THRESHOLD EXCEEDED - Triggering shutdown!")
                        trigger_shutdown()
                        # Reset timer to avoid repeated triggers
                        update_last_activity_time()
                else:
                    # First run - initialize
                    update_last_activity_time()
                    print("Initialized - starting idle timer")
            
        except Exception as e:
            print(f"Error in monitoring loop: {e}")
        
        # Wait for next check
        time.sleep(CHECK_INTERVAL)

if __name__ == '__main__':
    main()
