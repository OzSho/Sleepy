#!/usr/bin/env python3
"""
Simple Flask app that triggers WOL webhooks and shows splash page
Configured via environment variables for easy service addition
"""
from flask import Flask, render_template, request, redirect
import requests
import os
import socket
import json

app = Flask(__name__)

def parse_server_config():
    """
    Parse server configuration from environment variables
    Expected format: SERVER_<NAME>=webhook_url,target_url,check_ip,check_port,wait_time
    Example: SERVER_AI=http://ha:8123/api/webhook/wake_ai,http://jellyfin.com,192.168.31.12,8096,60
    """
    servers = {}
    
    for key, value in os.environ.items():
        if key.startswith('SERVER_'):
            name = key[7:].lower()  # Remove 'SERVER_' prefix
            parts = value.split(',')
            
            if len(parts) >= 5:
                servers[name] = {
                    'webhook_url': parts[0].strip(),
                    'target_url': parts[1].strip(),
                    'check_ip': parts[2].strip(),
                    'check_port': int(parts[3].strip()),
                    'wait_time': int(parts[4].strip())
                }
    
    return servers

# Load server configuration from environment
SERVERS = parse_server_config()

def is_server_online(ip, port=80, timeout=2):
    """Check if server is reachable"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((ip, port))
        sock.close()
        return result == 0
    except:
        return False

@app.route('/wake/<server>')
def wake_server(server):
    """Show confirmation page or redirect if already online"""
    server = server.lower()
    
    if server not in SERVERS:
        return f"Unknown server: {server}. Available: {', '.join(SERVERS.keys())}", 404
    
    config = SERVERS[server]
    
    # Check if server is already online
    if is_server_online(config['check_ip'], config['check_port']):
        # Server is already online, redirect immediately
        return redirect(config['target_url'], code=302)
    
    # Server is offline, show confirmation page
    return render_template('confirm.html', 
                         server=server.upper(),
                         server_lower=server,
                         target_url=config['target_url'])

@app.route('/wake/<server>/trigger')
def trigger_wake(server):
    """Actually trigger the webhook after user confirmation"""
    server = server.lower()
    
    if server not in SERVERS:
        return f"Unknown server: {server}. Available: {', '.join(SERVERS.keys())}", 404
    
    config = SERVERS[server]
    
    # Check if server came online already
    if is_server_online(config['check_ip'], config['check_port']):
        return redirect(config['target_url'], code=302)
    
    # Trigger the webhook
    try:
        requests.post(config['webhook_url'], timeout=2)
        print(f"Triggered webhook for {server}: {config['webhook_url']}")
    except Exception as e:
        print(f"Error triggering webhook for {server}: {e}")
    
    # Show splash page
    return render_template('splash.html', 
                         server=server.upper(),
                         target_url=config['target_url'],
                         wait_time=config['wait_time'])

@app.route('/status/<server>')
def check_status(server):
    """Check if a server is online"""
    server = server.lower()
    
    if server not in SERVERS:
        return {"online": False, "error": "Unknown server"}, 404
    
    config = SERVERS[server]
    online = is_server_online(config['check_ip'], config['check_port'])
    
    return {"online": online, "server": server}

@app.route('/servers')
def list_servers():
    """List all configured servers"""
    return {"servers": list(SERVERS.keys())}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
