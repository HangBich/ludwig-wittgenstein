import json
import time
import random
import psutil
import os
import paho.mqtt.client as mqtt
from datetime import datetime, timezone

# Cấu hình
MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
BASE_TOPIC = "home"
DEVICE_ID = "gateway-01"

def get_network_stats():
    # Lấy thông tin byte gửi/nhận
    net = psutil.net_io_counters()
    return {"bytes_sent": net.bytes_sent, "bytes_recv": net.bytes_recv}

def publish_data(client):
    timestamp = datetime.now(timezone.utc).isoformat()
    
    # Giả lập dữ liệu
    data = {
        "light": {"value": random.randint(0, 1000), "unit": "lux"},
        "motion": {"detected": random.choice([True, False])},
        "battery": {"level": random.randint(0, 100)},
        "network": get_network_stats()
    }

    for key, payload in data.items():
        payload.update({"device_id": DEVICE_ID, "timestamp": timestamp})
        topic = f"{BASE_TOPIC}/{'sensor' if key in ['light', 'motion'] else 'device'}/{key}"
        client.publish(topic, json.dumps(payload))
        print(f"Published to {topic}: {payload}")

def main():
    client = mqtt.Client(client_id=DEVICE_ID)

    # Xử lý lỗi kết nối
    while True:
        try:
            print(f"Connecting to {MQTT_BROKER}...")
            client.connect(MQTT_BROKER, MQTT_PORT, 60)
            break
        except Exception as e:
            print(f"Connection failed: {e}. Retrying in 5s...")
            time.sleep(5)

    client.loop_start()
    
    try:
        while True:
            publish_data(client)
            time.sleep(5)
    except KeyboardInterrupt:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()
