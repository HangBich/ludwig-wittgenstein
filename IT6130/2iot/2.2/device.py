"""
Bai 2.2 - PHIA THIET BI (he thong hai chieu hoan chinh)
=======================================================
Thiet bi nay lam CA HAI chieu de phuc vu dashboard:
  - UPLINK   : dinh ky publish telemetry (nhiet do, do am, trang thai den)
               -> dashboard ve bieu do, hien gia tri hien tai.
  - DOWNLINK : subscribe RPC va xu ly TWO-WAY (nhan lenh + tra ket qua)
               -> nut/cong tac tren dashboard dieu khien duoc thiet bi,
                  va doc duoc trang thai hien tai (getLight / getTemp).

Cach chay:
    1. Dien ACCESS_TOKEN cua thiet bi.
    2. python device.py   (chay TRUOC, de truoc khi gui lenh tu dashboard/app)
"""

import paho.mqtt.client as mqtt
import json
import time
import threading
import random

# ====== CAU HINH ======
TOKEN = "xtvEIl8gOqdpGBWux0LN"
BROKER = "thingsboard.cloud"
PORT = 1883
TELEMETRY_INTERVAL = 5          # giay giua moi lan gui telemetry
# ======================

TELEMETRY_TOPIC = "v1/devices/me/telemetry"
REQUEST_TOPIC = "v1/devices/me/rpc/request/+"

# Trang thai gia lap cua thiet bi
state = {"light": False, "temperature": 25.0, "humidity": 60.0}


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[device] Da ket noi ThingsBoard.")
        client.subscribe(REQUEST_TOPIC)        # san sang nhan lenh dieu khien
        print("[device] Da subscribe RPC. Bat dau gui telemetry...")
    else:
        print(f"[device] Ket noi that bai rc={rc}")


def on_message(client, userdata, msg):
    """Xu ly RPC TWO-WAY: doc lenh, thuc thi, va TRA KET QUA ve dung request_id."""
    request_id = msg.topic.split("/")[-1]
    command = json.loads(msg.payload)
    method = command.get("method")
    params = command.get("params")
    print(f"[device] Nhan RPC (id={request_id}): method={method}, params={params}")

    response = {}

    if method == "setLight":
        state["light"] = bool(params)
        print(f"[device] -> Den: {'BAT' if state['light'] else 'TAT'}")
        response = {"success": True, "light": state["light"]}

    elif method == "getLight":
        # Tra ve trang thai den hien tai
        response = {"light": state["light"]}

    elif method == "getTemperature":
        response = {"temperature": round(state["temperature"], 1)}

    else:
        response = {"error": f"unknown method {method}"}

    # TWO-WAY: publish ket qua ve topic response voi DUNG request_id
    # de server ghep cap lenh <-> ket qua.
    response_topic = f"v1/devices/me/rpc/response/{request_id}"
    client.publish(response_topic, json.dumps(response))
    print(f"[device] -> Da tra ket qua: {response}")


def telemetry_loop(client):
    """Luong rieng: dinh ky doc 'cam bien' (gia lap) va gui len cloud."""
    while True:
        # Gia lap doc cam bien
        # state["temperature"] = round(random.uniform(24.0, 30.0), 1)
        state["temperature"] = random.uniform(28.0, 34.0)
        state["humidity"] = round(random.uniform(50.0, 70.0), 1)

        payload = {
            "temperature": state["temperature"],
            "humidity": state["humidity"],
            "light": state["light"],
        }
        client.publish(TELEMETRY_TOPIC, json.dumps(payload))
        print(f"[device] Gui telemetry: {payload}")
        time.sleep(TELEMETRY_INTERVAL)


def main():
    client = mqtt.Client()
    client.username_pw_set(TOKEN)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER, PORT, keepalive=60)

    # Chay vong telemetry o luong nen, vong MQTT o luong chinh.
    t = threading.Thread(target=telemetry_loop, args=(client,), daemon=True)
    client.loop_start()      # xu ly MQTT (nhan RPC) o nen
    t.start()                # bat dau gui telemetry

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[device] Dung.")
        client.loop_stop()


if __name__ == "__main__":
    main()
