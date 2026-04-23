"""
Smart Farm Monitoring System - Flask Backend
Endpoints for sensor data, blockchain storage, alerts, and control.
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import sys
import os
import time
import random

sys.path.insert(0, os.path.dirname(__file__))
from blockchain import farm_blockchain
from iot_simulator import read_sensors
data = read_sensors()

app = Flask(__name__, static_folder="../frontend", static_url_path="")
CORS(app)

# ─── Seed some initial blockchain data ───────────────────────────────────────
def seed_initial_data(n=10):
    for i in range(n):
        data = sensor.read_sensors()
        data["timestamp_iso"] = f"2025-04-{str(i+1).zfill(2)}T{random.randint(6,18):02d}:{random.randint(0,59):02d}:00"
        farm_blockchain.add_sensor_data(data)

seed_initial_data(12)

# ─── Routes ──────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory("../frontend", "index.html")

@app.route("/api/sensor/latest", methods=["GET"])
def get_latest_sensor():
    """Read fresh sensor data, store on blockchain, return with analysis"""
    data = sensor.read_sensors()
    block = farm_blockchain.add_sensor_data(data)
    analysis = alert_engine.analyze(data)

    return jsonify({
        "success": True,
        "sensor_data": data,
        "analysis": analysis,
        "block": {
            "index": block.index,
            "hash": block.hash,
            "previous_hash": block.previous_hash,
            "timestamp": block.timestamp,
            "nonce": block.nonce
        }
    })

@app.route("/api/sensor/history", methods=["GET"])
def get_sensor_history():
    """Return historical sensor readings from blockchain"""
    limit = int(request.args.get("limit", 20))
    chain = farm_blockchain.get_chain_as_dict()
    readings = [b for b in chain if b["data"].get("type") == "SENSOR_READING"]
    readings = readings[-limit:][::-1]  # Latest first
    return jsonify({"success": True, "count": len(readings), "history": readings})

@app.route("/api/blockchain/chain", methods=["GET"])
def get_blockchain():
    """Return the full blockchain"""
    chain = farm_blockchain.get_chain_as_dict()
    valid, msg = farm_blockchain.is_chain_valid()
    return jsonify({
        "success": True,
        "chain_length": len(chain),
        "is_valid": valid,
        "validation_message": msg,
        "chain": chain
    })

@app.route("/api/blockchain/validate", methods=["GET"])
def validate_blockchain():
    valid, msg = farm_blockchain.is_chain_valid()
    return jsonify({"is_valid": valid, "message": msg, "blocks": len(farm_blockchain.chain)})

@app.route("/api/blockchain/stats", methods=["GET"])
def get_stats():
    stats = farm_blockchain.get_statistics()
    return jsonify({"success": True, "statistics": stats})

@app.route("/api/pump/control", methods=["POST"])
def control_pump():
    """Toggle irrigation pump"""
    body = request.get_json(force=True)
    state = body.get("state", False)
    result = sensor.toggle_pump(state)
    action = "PUMP_ON" if state else "PUMP_OFF"
    farm_blockchain.add_sensor_data({
        "type": "CONTROL_EVENT",
        "action": action,
        "triggered_by": "DASHBOARD_USER",
        "device_id": sensor.device_id,
        "field_id": sensor.field_id
    })
    return jsonify({"success": True, "pump_active": result, "message": f"Pump {'activated' if state else 'deactivated'}"})

@app.route("/api/alerts", methods=["GET"])
def get_alerts():
    data = sensor.read_sensors()
    analysis = alert_engine.analyze(data)
    return jsonify({
        "success": True,
        "alerts": analysis["alerts"],
        "status": analysis["status"],
        "alert_count": analysis["alert_count"]
    })

@app.route("/api/system/status", methods=["GET"])
def system_status():
    valid, msg = farm_blockchain.is_chain_valid()
    return jsonify({
        "system": "Smart Farm Monitoring System",
        "version": "1.0.0",
        "blockchain_valid": valid,
        "total_blocks": len(farm_blockchain.chain),
        "device_id": sensor.device_id,
        "field_id": sensor.field_id,
        "pump_active": sensor._pump_active,
        "uptime": "Online"
    })

if __name__ == "__main__":
    print("🌾 Smart Farm Monitoring System starting...")
    print("🔗 Blockchain initialized with", len(farm_blockchain.chain), "blocks")
    app.run(host="0.0.0.0", port=5000, debug=True)