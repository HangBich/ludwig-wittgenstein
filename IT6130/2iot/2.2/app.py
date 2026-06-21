"""
Bai 2.2 - PHIA UNG DUNG (he thong hai chieu hoan chinh)
=======================================================
Ung dung dieu khien thiet bi va doc du lieu qua REST API:
  - Gui RPC TWO-WAY: gui lenh + CHO ket qua tra ve (vd hoi trang thai den).
  - Doc telemetry moi nhat cua thiet bi (chieu len) qua REST.

Day la phan "dieu khien tu code" song song voi nut bam tren Dashboard.
Ca hai (app.py va Dashboard) deu di qua cung REST API/RPC cua ThingsBoard.

Cach chay:
    1. Dien username/password tai khoan.
    2. Chay device.py o terminal 1 TRUOC.
    3. python app.py o terminal 2.
"""

import requests

# ====== CAU HINH ======
BASE = "https://thingsboard.cloud"
USERNAME = "hangbich2605@gmail.com"     # tai khoan ThingsBoard
PASSWORD = "24244264"
DEVICE_ID = None        # None = tu lay thiet bi dau tien
# ======================


def login():
    r = requests.post(f"{BASE}/api/auth/login",
                      json={"username": USERNAME, "password": PASSWORD})
    r.raise_for_status()
    print("[app] Dang nhap thanh cong.")
    return {"X-Authorization": f"Bearer {r.json()['token']}"}


def get_first_device_id(headers):
    r = requests.get(f"{BASE}/api/tenant/devices?page=0&pageSize=10", headers=headers)
    r.raise_for_status()
    devices = r.json()["data"]
    if not devices:
        raise RuntimeError("Khong co thiet bi.")
    for d in devices:
        print(f"[app] Thiet bi: {d['name']} -> id={d['id']['id']}")
    return devices[0]["id"]["id"]


def send_twoway_rpc(headers, device_id, method, params=None):
    """Gui RPC two-way: gui lenh & CHO ket qua. Tra ve JSON ket qua tu thiet bi."""
    body = {"method": method, "params": params}
    r = requests.post(f"{BASE}/api/rpc/twoway/{device_id}",
                      json=body, headers=headers)
    r.raise_for_status()
    result = r.json() if r.text else {}
    print(f"[app] RPC two-way {body} -> ket qua: {result}")
    return result


def get_latest_telemetry(headers, device_id, keys="temperature,humidity,light"):
    """Doc gia tri telemetry moi nhat cua thiet bi qua REST API."""
    url = (f"{BASE}/api/plugins/telemetry/DEVICE/{device_id}"
           f"/values/timeseries?keys={keys}")
    r = requests.get(url, headers=headers)
    r.raise_for_status()
    data = r.json()
    print(f"[app] Telemetry moi nhat: {data}")
    return data


def main():
    headers = login()
    device_id = DEVICE_ID or get_first_device_id(headers)

    # 1) Bat den (two-way -> nhan xac nhan tu thiet bi)
    send_twoway_rpc(headers, device_id, method="setLight", params=True)

    # 2) Hoi lai trang thai den (two-way doc gia tri)
    send_twoway_rpc(headers, device_id, method="getLight")

    # 3) Doc telemetry moi nhat (chieu len)
    get_latest_telemetry(headers, device_id)


if __name__ == "__main__":
    main()
