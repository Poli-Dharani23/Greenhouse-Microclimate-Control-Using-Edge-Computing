"""
Greenhouse Microclimate Control Using Edge Computing
Flask Web Application & Real-Time Edge Processing Server
"""

import threading
import time
from flask import Flask, render_template, jsonify, request
from config import SIMULATION_INTERVAL_SECONDS
import database
from edge_processor import EdgeProcessor
from sensor_simulator import SensorSimulator

app = Flask(__name__)

# Initialize database
database.init_db()

# State
simulator = SensorSimulator()
edge = EdgeProcessor()

simulation_running = True
simulation_paused = False
latest_result = None
lock = threading.Lock()

def simulation_worker():
    """Background thread generating and processing readings every 2 seconds."""
    global latest_result
    while True:
        if simulation_running and not simulation_paused:
            with lock:
                raw = simulator.generate_reading()
                result = edge.process(raw)
                latest_result = result
        time.sleep(SIMULATION_INTERVAL_SECONDS)

# Launch background simulation thread
sim_thread = threading.Thread(target=simulation_worker, daemon=True)
sim_thread.start()

# --- WEB PAGE ROUTES ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/monitoring')
def monitoring():
    return render_template('monitoring.html')

@app.route('/analytics')
def analytics():
    return render_template('analytics.html')

@app.route('/architecture')
def architecture():
    return render_template('architecture.html')

# --- API ENDPOINTS ---

@app.route('/api/sensor-data', methods=['GET'])
def get_sensor_data():
    """Returns the latest raw, filtered, and decision data."""
    global latest_result
    with lock:
        if latest_result is None:
            raw = simulator.generate_reading()
            latest_result = edge.process(raw)
        return jsonify(latest_result)

@app.route('/api/status', methods=['GET'])
def get_status():
    """Returns current microclimate status and active actuators."""
    with lock:
        stats = edge.get_statistics()
        if latest_result:
            return jsonify({
                'status': latest_result['decision']['status'],
                'status_message': latest_result['decision']['status_message'],
                'actuators': latest_result['decision']['actuators'],
                'active_reasons': latest_result['decision']['active_reasons'],
                'stats': stats,
                'is_demo': simulator.is_demo,
                'demo_stage': simulator.demo_stages[simulator.demo_stage_index]['title'] if simulator.is_demo else None
            })
        return jsonify({'status': 'INITIALIZING', 'actuators': edge.previous_actuators, 'stats': stats})

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Returns recent alerts from the SQLite database."""
    alerts = database.get_recent_alerts(limit=50)
    return jsonify(alerts)

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Returns dynamic runtime performance metrics and data reduction ratio."""
    with lock:
        return jsonify(edge.get_statistics())

@app.route('/api/architecture', methods=['GET'])
def get_architecture():
    """Returns system architecture layers specification."""
    return jsonify({
        'layers': [
            {'name': 'Device Layer', 'components': ['Temperature Sensor', 'Humidity Sensor', 'Soil Moisture Sensor', 'Light Intensity Sensor']},
            {'name': 'Edge Layer', 'components': ['Physical Validation', '5-Sample Median Filter', 'Threshold Engine', 'Local Actuator Decision']},
            {'name': 'Cloud Layer', 'components': ['SQLite Filtered Store', 'Alerts Registry', 'Periodic Aggregations', 'Control Audit Log']},
            {'name': 'Presentation Layer', 'components': ['Real-Time Dashboard', 'Live Chart.js Streams', 'Edge vs Cloud Metrics']}
        ]
    })

@app.route('/api/start', methods=['POST'])
def start_simulation():
    global simulation_running, simulation_paused
    simulation_running = True
    simulation_paused = False
    return jsonify({'status': 'started'})

@app.route('/api/pause', methods=['POST'])
def pause_simulation():
    global simulation_paused
    simulation_paused = True
    return jsonify({'status': 'paused'})

@app.route('/api/stop', methods=['POST'])
def stop_simulation():
    global simulation_running
    simulation_running = False
    return jsonify({'status': 'stopped'})

@app.route('/api/reset', methods=['POST'])
def reset_simulation():
    global latest_result
    with lock:
        simulator.reset()
        edge.reset()
        latest_result = None
    return jsonify({'status': 'reset_complete'})

@app.route('/api/scenario', methods=['POST'])
def trigger_scenario():
    data = request.get_json() or {}
    mode = data.get('mode', 'NORMAL').upper()
    with lock:
        if mode == 'DEMO':
            simulator.start_demo()
        else:
            simulator.set_mode(mode)
    return jsonify({'mode': mode, 'is_demo': simulator.is_demo})

if __name__ == '__main__':
    print("==================================================================")
    print(" 🌱 Greenhouse Microclimate Control Using Edge Computing")
    print(" Academic Case Study - Real-Time Simulation Server")
    print(" Running on: http://127.0.0.1:5000")
    print("==================================================================")
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
