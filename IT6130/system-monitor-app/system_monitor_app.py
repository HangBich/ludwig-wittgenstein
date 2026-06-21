import json
import os
import random
import time
import psutil
from datetime import datetime, timezone
import paho.mqtt.client as mqtt


MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "system/info")
DEVICE_ID = os.getenv("DEVICE_ID", "system-monitor-01")
BASE_TOPIC = os.getenv("MQTT_TOPIC", "system/info")
PUBLISH_INTERVAL = float(os.getenv("PUBLISH_INTERVAL", "2"))


def publish_system_data():
    # Get system data.
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage("/").percent
    timestamp = datetime.now(timezone.utc).isoformat()
    
    # Đóng gói dữ liệu dạng JSON cho từng sub-topic riêng lẻ (Yêu cầu 3)
    payload_cpu = {
        "device_id": DEVICE_ID,
        "cpu_percent": cpu,
        "timestamp": timestamp,
    }
    payload_ram = {
        "device_id": DEVICE_ID,
        "ram_percent": ram,
        "timestamp": timestamp,
    }
    payload_disk = {
        "device_id": DEVICE_ID,
        "disk_percent": disk,
        "timestamp": timestamp,
    }
    # Thực hiện publish vào các topic riêng biệt 
    client.publish(f"{BASE_TOPIC}/cpu", json.dumps(payload_cpu))
    client.publish(f"{BASE_TOPIC}/ram", json.dumps(payload_ram))
    client.publish(f"{BASE_TOPIC}/disk", json.dumps(payload_disk))

    print(f"[{timestamp}] Data published to sub-topics under {BASE_TOPIC}/")
    time.sleep(PUBLISH_INTERVAL)


def main():
    # Create an MQTT client.
    client = mqtt.Client(client_id=DEVICE_ID)

    # 4. Xử lý lỗi khi không kết nối được MQTT broker 
    connected = False 
    while not connected: 
        try: 
            print(f"Connecting to MQTT broker at {MQTT_BROKER}:{MQTT_PORT} ...")
            client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
            connected = True
            print("Successfully connected to MQTT broker!")
        except Exception as e: 
            print(f"Failed to connect. Error: {e}. Retrying in 5 seconds...")

    while True:
        publish_system_data(client)

if __name__ == "__main__":
    main()


