# test_login.py
import requests

url = "http://127.0.0.1:8000/auth/login"
data = {"username":"admin", "password":"ChangeMe123!"}
res = requests.post(url, data=data)   # `data=` -> form-encoded
print("status:", res.status_code)
print("response:", res.text)
