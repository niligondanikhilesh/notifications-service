from redis import Redis
from prometheus_client import Counter, start_http_server
import json
import time

redis = Redis(host="redis", port=6379)

# Prometheus metrics
PROCESSED = Counter('notifications_processed_total', 'Total processed', ['type'])
FAILED = Counter('notifications_failed_total', 'Total failed')

# Start metrics server
start_http_server(8001)

print("Worker started! Waiting for notifications... 🔔")

while True:
    try:
        # Pop from Redis queue
        item = redis.brpop("notifications", timeout=5)
        if item:
            notification = json.loads(item[1])
            print(f"Processing: [{notification['type']}] {notification['message']}")
            time.sleep(0.5)  # Simulate processing
            PROCESSED.labels(type=notification['type']).inc()
            print(f"✅ Processed notification {notification['id']}")
    except Exception as e:
        FAILED.inc()
        print(f"❌ Error: {e}")
        time.sleep(1)
