import paho.mqtt.client as mqtt
import requests
import json
import time
import random

HOST = "thingsboard.cloud"

PROVISION_KEY = "yup4jd72uxw5jbrmjb3r"
PROVISION_SECRET = "lknfkrw9oh9cmtltg67a"
DEVICE_NAME = "my-device-lab1"

ACCESS_TOKEN = ""

# ==========================================
# BÀI 1: ĐĂNG KÝ THIẾT BỊ (PROVISIONING)
# ==========================================
def on_provision_message(client, userdata, msg):
    global ACCESS_TOKEN
    res = json.loads(msg.payload)
    if "credentialsValue" in res:
        ACCESS_TOKEN = res["credentialsValue"]
        print(f"\n[Bài 1 - Provision] Thành công! ACCESS_TOKEN: {ACCESS_TOKEN}")
    else:
        print("\n[Bài 1 - Provision] Lỗi không nhận được token:", res)

print("Đang gửi yêu cầu Provisioning...")
client_prov = mqtt.Client()
client_prov.username_pw_set("provision")
client_prov.on_message = on_provision_message

client_prov.connect(HOST, 1883, 60)
client_prov.loop_start()

# Subscribe topic nhận phản hồi
client_prov.subscribe("/provision/response")

# Publish thông tin đăng ký
req = {
    "deviceName": DEVICE_NAME,
    "provisionDeviceKey": PROVISION_KEY,
    "provisionDeviceSecret": PROVISION_SECRET
}
client_prov.publish("/provision/request", json.dumps(req))

# Chờ đến khi lấy được Token
while ACCESS_TOKEN == "":
    time.sleep(0.5)

client_prov.loop_stop()
client_prov.disconnect()


# ==========================================
# BÀI 2 & BÀI 3: GỬI TELEMETRY (NHIỆT ĐỘ, ĐỘ ẨM)
# ==========================================
print("\nBắt đầu gửi Telemetry (Nhiệt độ & Độ ẩm) qua MQTT và HTTP...")

# --- Setup Bài 2 (MQTT) ---
client_mqtt = mqtt.Client()
client_mqtt.username_pw_set(ACCESS_TOKEN) # Dùng token vừa lấy được làm username
client_mqtt.connect(HOST, 1883, 60)
client_mqtt.loop_start()
MQTT_TOPIC = "v1/devices/me/telemetry"

# --- Setup Bài 3 (HTTP) ---
HTTP_URL = f"https://{HOST}/api/v1/{ACCESS_TOKEN}/telemetry"

try:
    while True:
        # Giả lập dữ liệu cảm biến
        # Trộn 2 loại telemetry vào chung 1 payload JSON
        data = {
            "temperature": round(random.uniform(20.0, 35.0), 1),
            "humidity": round(random.uniform(40.0, 80.0), 1)
        }

        # Gửi qua MQTT (Bài 2)
        client_mqtt.publish(MQTT_TOPIC, json.dumps(data))
        print(f"➜ [MQTT] Đã gửi: {data}")
        time.sleep(2) # Chờ 2 giây

        # Tạo dữ liệu mới
        data = {
            "temperature": round(random.uniform(20.0, 35.0), 1),
            "humidity": round(random.uniform(40.0, 80.0), 1)
        }

        # Gửi qua HTTP (Bài 3)
        res = requests.post(HTTP_URL, json=data)
        print(f"➜ [HTTP] Đã gửi (Status code: {res.status_code}): {data}")
        time.sleep(2) # Chờ 2 giây

except KeyboardInterrupt:
    print("\nĐã dừng mô phỏng gửi dữ liệu.")
    client_mqtt.loop_stop()
    client_mqtt.disconnect()
