"""
Bai 2.1 - PHIA THIET BI (4b)
============================
Gia lap mot thiet bi IoT bang Python.
Thiet bi ket noi MQTT toi ThingsBoard, subscribe topic RPC va lang nghe lenh.
Voi RPC one-way: thiet bi chi NHAN lenh va thuc thi, KHONG can tra ket qua.

Cach chay:
    1. Dien ACCESS_TOKEN cua thiet bi (lay tu buoi 1 - khi provision).
    2. Chay TRUOC app.py:   python device.py
    3. Thiet bi se dung yen "lang nghe" -> terminal im lang la BINH THUONG.
"""

import paho.mqtt.client as mqtt
import json

# ====== CAU HINH ======
TOKEN = "xtvEIl8gOqdpGBWux0LN"      # token dinh danh thiet bi (username MQTT)
BROKER = "thingsboard.cloud"               # dia chi ThingsBoard
PORT = 1883                                # cong MQTT khong ma hoa
# ===================================================

# Topic thiet bi subscribe de nhan moi lenh RPC.
# Dau '+' la wildcard: subscribe 1 lan, nhan moi request bat ke request_id.
REQUEST_TOPIC = "v1/devices/me/rpc/request/+"

# Trang thai gia lap cua thiet bi (vd: bong den)
state = {"light": False}


def on_connect(client, userdata, flags, rc):
    """Goi khi ket noi MQTT thanh cong. Subscribe topic RPC NGAY tai day
    de chac chan da san sang truoc khi server gui lenh."""
    if rc == 0:
        print("[device] Da ket noi ThingsBoard. Dang cho lenh RPC...")
        client.subscribe(REQUEST_TOPIC)
    else:
        print(f"[device] Ket noi that bai, ma loi rc={rc}")


def on_message(client, userdata, msg):
    """Callback goi moi khi co lenh RPC toi.
    Topic dang: v1/devices/me/rpc/request/5  ->  request_id = 5
    Payload dang: {"method": "setLight", "params": true}
    """
    request_id = msg.topic.split("/")[-1]          # tach request_id (phan tu cuoi)
    command = json.loads(msg.payload)              # doc JSON lenh
    method = command.get("method")
    params = command.get("params")

    print(f"[device] Nhan lenh (request_id={request_id}): "
          f"method={method}, params={params}")

    # ----- THUC THI HANH DONG -----
    # Lab: chi in ra man hinh. Thiet bi that: bat GPIO, relay, dong co...
    if method == "setLight":
        state["light"] = bool(params)
        print(f"[device] -> Den hien dang: {'BAT' if state['light'] else 'TAT'}")
    else:
        print(f"[device] -> Lenh khong xac dinh: {method}")

    # One-way: KHONG can publish ket qua tra ve. Day la diem khac voi two-way.


def main():
    client = mqtt.Client()
    client.username_pw_set(TOKEN)        # username = ACCESS_TOKEN, khong can password
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT, keepalive=60)
    # Vong lap giu chuong trinh chay mai de cho lenh. Ctrl+C de dung.
    client.loop_forever()


if __name__ == "__main__":
    main()
