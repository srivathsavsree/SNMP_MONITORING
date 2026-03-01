from flask import Flask, jsonify, render_template, request
from pymongo import MongoClient
from datetime import datetime, timezone
import time
import threading
import os
from config import *
from alerts.telegram_alert import send_alert
from ml.predictor import predict_status

app = Flask(__name__)

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
col = db[COLLECTION]
col.create_index([("device", 1), ("timestamp", -1)])

last_alert_sent = {}
last_heartbeat_sent = {}

def _normalize_timestamp(value):
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)

    if isinstance(value, dict) and "$date" in value:
        value = value["$date"]

    if isinstance(value, str):
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
        except ValueError:
            return None

    return None


def _should_send(map_obj, key, cooldown_seconds):
    now = time.time()
    last = map_obj.get(key, 0)
    if now - last >= cooldown_seconds:
        map_obj[key] = now
        return True
    return False


def _device_status(alerts):
    return "DOWN" if "DEVICE DOWN" in alerts else "ONLINE"


def _send_heartbeat(doc, prediction, alerts):
    device = doc.get("device", "UNKNOWN")
    if not _should_send(last_heartbeat_sent, device, HEARTBEAT_INTERVAL_SECONDS):
        return

    status = _device_status(alerts)
    msg = (
        f"ℹ️ {device} STATUS (Hourly)\n"
        f"Status: {status}\n"
        f"Prediction: {prediction}\n"
        f"CPU: {doc.get('CPU_Utilization', '-') }%\n"
        f"Memory: {doc.get('Memory_Used', '-') }\n"
        f"Temp: {doc.get('Temperature', '-') }°C\n"
        f"Uptime: {doc.get('uptime', '-') }"
    )
    send_alert(msg)


def _send_alerts(doc, prediction, alerts):
    if not alerts:
        return

    device = doc.get("device", "UNKNOWN")
    if not _should_send(last_alert_sent, device, ALERT_COOLDOWN_SECONDS):
        return

    msg = f"🚨 {device} ALERT:\n" + "\n".join(alerts)
    if prediction in {"WARNING", "CRITICAL"}:
        msg += f"\nPrediction: {prediction}"
    send_alert(msg)


def _to_int(value, fallback=0):
    try:
        if value is None:
            return fallback
        return int(float(value))
    except (ValueError, TypeError):
        return fallback


def check_alerts(doc, prediction=None, notify=True):
    alerts = []

    cpu = _to_int(doc.get("CPU_Utilization"))
    temp = _to_int(doc.get("Temperature"))

    if cpu > CPU_CRIT:
        alerts.append("CPU CRITICAL")
    elif cpu > CPU_WARN:
        alerts.append("CPU WARNING")

    if temp > TEMP_CRIT:
        alerts.append("HIGH TEMPERATURE")

    if prediction in {"WARNING", "CRITICAL"}:
        alerts.append(f"PREDICTION {prediction}")

    last_seen = _normalize_timestamp(doc.get("timestamp"))
    if last_seen:
        now = datetime.now(timezone.utc)
        if (now - last_seen).total_seconds() > DEVICE_TIMEOUT:
            alerts.append("DEVICE DOWN")

    if notify:
        _send_alerts(doc, prediction, alerts)
        _send_heartbeat(doc, prediction, alerts)

    return alerts

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/devices")
def devices():
    return jsonify(col.distinct("device"))

@app.route("/api/data/<device>")
def data(device):
    docs = list(col.find({"device": device}).sort("timestamp", -1).limit(20))

    for d in docs:
        d["_id"] = str(d["_id"])
        d["prediction"] = predict_status(d)
        d["alerts"] = check_alerts(d, d["prediction"], notify=False)

    return jsonify(docs)


@app.route("/api/latest/<device>")
def latest(device):
    doc = col.find_one({"device": device}, sort=[("timestamp", -1)])
    if not doc:
        return jsonify({})

    doc["_id"] = str(doc["_id"])
    doc["prediction"] = predict_status(doc)
    doc["alerts"] = check_alerts(doc, doc["prediction"], notify=False)

    return jsonify(doc)


@app.route("/api/history/<device>")
def history(device):
    try:
        limit = int(request.args.get("limit", 60))
    except ValueError:
        limit = 60

    limit = max(1, min(limit, 300))
    docs = list(col.find({"device": device}).sort("timestamp", -1).limit(limit))

    for d in docs:
        d["_id"] = str(d["_id"])

    return jsonify(docs)


def monitor_devices_once():
    devices = col.distinct("device")
    for device in devices:
        doc = col.find_one({"device": device}, sort=[("timestamp", -1)])
        if not doc:
            continue
        prediction = predict_status(doc)
        check_alerts(doc, prediction, notify=True)


def start_background_monitor():
    def _loop():
        while True:
            try:
                monitor_devices_once()
            except Exception:
                pass
            time.sleep(MONITOR_INTERVAL_SECONDS)

    thread = threading.Thread(target=_loop, daemon=True)
    thread.start()

if __name__ == "__main__":
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        start_background_monitor()
    app.run(debug=True, use_reloader=False)
