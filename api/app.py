from flask import Flask, request, jsonify
from redis import Redis
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
import json
import uuid
import time

app = Flask(__name__)
redis = Redis(host="redis", port=6379)

# Prometheus metrics
NOTIFICATIONS_SENT = Counter('notifications_sent_total', 'Total notifications sent', ['type'])
API_REQUESTS = Counter('api_requests_total', 'Total API requests', ['endpoint'])

@app.route("/")
def home():
    API_REQUESTS.labels(endpoint='/').inc()
    return jsonify({"status": "Notification API Running! 🚀"})

@app.route("/notify", methods=["POST"])
def notify():
    API_REQUESTS.labels(endpoint='/notify').inc()
    data = request.json
    if not data or 'message' not in data or 'type' not in data:
        return jsonify({"error": "message and type required!"}), 400

    notification = {
        "id": str(uuid.uuid4()),
        "message": data["message"],
        "type": data["type"],
        "timestamp": time.time()
    }

    # Push to Redis queue
    redis.lpush("notifications", json.dumps(notification))
    NOTIFICATIONS_SENT.labels(type=data["type"]).inc()

    return jsonify({
        "status": "Notification queued! ✅",
        "id": notification["id"]
    })

@app.route("/queue-size")
def queue_size():
    API_REQUESTS.labels(endpoint='/queue-size').inc()
    size = redis.llen("notifications")
    return jsonify({"queue_size": size})

@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
