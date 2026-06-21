"""
Bai 2.1 - PHIA UNG DUNG (4a)
============================
Dong vai ung dung dieu khien. Gui lenh RPC ONE-WAY toi thiet bi qua REST API.

Luong:
    1. Dang nhap /api/auth/login   -> lay JWT token (token cua TAI KHOAN).
    2. Lay deviceId tu /api/tenant/devices.
    3. Gui POST /api/rpc/oneway/{deviceId}  kem method & params.
       (one-way: gui & quen, KHONG cho ket qua tra ve.)

Cach chay:
    1. Dien username/password tai khoan ThingsBoard.
    2. Chay device.py o terminal 1 TRUOC.
    3. Chay app.py o terminal 2:  python app.py
    4. Quay lai terminal 1 xem thiet bi in lenh -> dieu khien thanh cong.
"""

import requests

# ====== CAU HINH ======
BASE = "https://thingsboard.cloud"
USERNAME = "hangbich2605@gmail.com"     # tai khoan ThingsBoard
PASSWORD = "24244264"
# Co the de None de tu dong lay thiet bi dau tien, hoac dien deviceId cu the.
DEVICE_ID = None                   
# ===================================================


def login():
    """Dang nhap lay JWT token. Tra ve header X-Authorization dung cho moi request sau."""
    r = requests.post(
        f"{BASE}/api/auth/login",
        json={"username": USERNAME, "password": PASSWORD},
    )
    r.raise_for_status()
    jwt = r.json()["token"]
    print("[app] Dang nhap thanh cong, da lay JWT.")
    return {"X-Authorization": f"Bearer {jwt}"}


def get_first_device_id(headers):
    """Lay danh sach thiet bi (co phan trang) va tra ve id cua thiet bi dau tien."""
    r = requests.get(
        f"{BASE}/api/tenant/devices?page=0&pageSize=10",
        headers=headers,
    )
    r.raise_for_status()
    devices = r.json()["data"]
    if not devices:
        raise RuntimeError("Khong co thiet bi nao trong tai khoan.")
    for d in devices:
        print(f"[app] Thiet bi: {d['name']}  ->  id = {d['id']['id']}")
    # deviceId nam o d["id"]["id"]
    return devices[0]["id"]["id"]


def send_oneway_rpc(headers, device_id, method, params):
    """Gui lenh RPC one-way: gui & quen, khong cho ket qua."""
    body = {"method": method, "params": params}
    r = requests.post(
        f"{BASE}/api/rpc/oneway/{device_id}",
        json=body,
        headers=headers,
    )
    r.raise_for_status()
    print(f"[app] Da gui lenh one-way: {body}  (HTTP {r.status_code})")


def main():
    headers = login()
    device_id = DEVICE_ID or get_first_device_id(headers)

    # Gui lenh bat den
    send_oneway_rpc(headers, device_id, method="setLight", params=True)


if __name__ == "__main__":
    main()
