# a_trigger.py - 运行在主机 A 上
# ssh_controller.py (第五台机器上运行)
import paramiko
import json
import base64
import requests
data_to_send = {
    "uuid": 'c4305899-3ac2-4403-9e6c-47ef0f9c7408',
    "userName": 'admin',
    "userID": 'admin'
}
json_str = json.dumps(data_to_send, ensure_ascii=False)
import urllib.parse
json_b64 = base64.urlsafe_b64encode(json_str.encode('utf-8')).decode('utf-8')
# 前端實際運行端口（Vite 預設 5173）
vue_url = f"http://10.40.92.89:5173/?data={json_b64}"

requests.get('http://10.40.92.89:5001/open', params={'url': vue_url})


print("程序暂停，按回车键继续...")
input()  # 等待用户按回车
print("继续执行后续代码...")


import requests

# 改為呼叫後端新端點，按 userID 強制登出（端口依據日誌為 5050）
requests.post(
    "http://10.40.92.89:5050/api/auth/external-logout",
    json={
        "userID": data_to_send["userID"],
        "userName": data_to_send.get("userName")
    },
    timeout=3
)