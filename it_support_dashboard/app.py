from flask import Flask, render_template, request, jsonify
import psutil
import socket
import json
import datetime
import logging
import os
import platform

app = Flask(__name__)

# Configure logging for network errors
logging.basicConfig(filename='data/network_errors.log', level=logging.INFO, 
                    format='%(asctime)s - %(message)s')

# File to store tickets
TICKETS_FILE = 'data/tickets.json'

# Simulated AI suggestions for common issues
AI_SUGGESTIONS = {
    "high_cpu": "High CPU usage detected. Try closing unnecessary applications or restarting your system.",
    "high_ram": "RAM usage is high. Close unused programs or increase virtual memory.",
    "no_internet": "No internet connection. Try restarting your modem or checking your network cables.",
    "disk_full": "Disk space is low. Clear temporary files or delete unnecessary data."
}

def get_system_health():
    # Get CPU, RAM, and Disk usage
    cpu_usage = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    # Use 'C:\\' on Windows, '/' on Unix-like systems
    disk_path = 'C:\\' if platform.system() == 'Windows' else '/'
    disk = psutil.disk_usage(disk_path)
    
    health = {
        "cpu": cpu_usage,
        "ram": ram.percent,
        "disk": disk.percent,
        "issues": []
    }
    
    # Check for issues
    if cpu_usage > 80:
        health["issues"].append({"type": "high_cpu", "message": AI_SUGGESTIONS["high_cpu"]})
    if ram.percent > 80:
        health["issues"].append({"type": "high_ram", "message": AI_SUGGESTIONS["high_ram"]})
    if disk.percent > 90:
        health["issues"].append({"type": "disk_full", "message": AI_SUGGESTIONS["disk_full"]})
    
    return health

def check_internet():
    try:
        socket.create_connection(("www.google.com", 80), timeout=2)
        return {"status": "Internet OK", "error": None}
    except OSError as e:
        error_msg = f"No internet connection: {str(e)}"
        logging.info(error_msg)
        return {"status": "No Connection", "error": AI_SUGGESTIONS["no_internet"]}

def load_tickets():
    if not os.path.exists(TICKETS_FILE):
        return []
    with open(TICKETS_FILE, 'r') as f:
        return json.load(f)

def save_tickets(tickets):
    with open(TICKETS_FILE, 'w') as f:
        json.dump(tickets, f, indent=4)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/system_health', methods=['GET'])
def system_health():
    health = get_system_health()
    return jsonify(health)

@app.route('/network_status', methods=['GET'])
def network_status():
    status = check_internet()
    return jsonify(status)

@app.route('/tickets', methods=['GET', 'POST'])
def tickets():
    if request.method == 'POST':
        data = request.json
        tickets = load_tickets()
        new_ticket = {
            "id": len(tickets) + 1,
            "issue": data['issue'],
            "status": "open",
            "technician": "Admin",
            "created_at": datetime.datetime.now().isoformat(),
            "solution": AI_SUGGESTIONS.get(data['issue'].lower(), "Please provide more details for a solution.")
        }
        tickets.append(new_ticket)
        save_tickets(tickets)
        return jsonify(new_ticket)
    return jsonify(load_tickets())

@app.route('/close_ticket/<int:ticket_id>', methods=['POST'])
def close_ticket(ticket_id):
    tickets = load_tickets()
    for ticket in tickets:
        if ticket['id'] == ticket_id:
            ticket['status'] = 'closed'
            break
    save_tickets(tickets)
    return jsonify({"status": "success"})

@app.route('/report', methods=['GET'])
def report():
    health = get_system_health()
    tickets = load_tickets()
    network = check_internet()
    
    report = {
        "system_issues": health["issues"],
        "tickets_handled": len([t for t in tickets if t['status'] == 'closed']),
        "open_tickets": len([t for t in tickets if t['status'] == 'open']),
        "network_status": network["status"],
        "solutions_suggested": [t['solution'] for t in tickets]
    }
    return jsonify(report)

if __name__ == '__main__':
    app.run(debug=True)