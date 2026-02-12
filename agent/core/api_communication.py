import requests
import json
from datetime import datetime

class JSONFormatter:
    def __init__(self, device_id):
        self.device_id = device_id

    def format_data(self, risk_score, suspicious_keywords, active_app, usage_time):
        data = {
            "device_id": self.device_id,
            "timestamp": datetime.utcnow().isoformat(),
            "risk_score": risk_score,
            "suspicious_keywords": suspicious_keywords,
            "active_app": active_app,
            "usage_time": int(usage_time)
        }
        return data

class SecurePOSTRequests:
    def __init__(self, backend_url, api_token):
        self.backend_url = backend_url
        self.api_token = api_token

    def send_data(self, data):
        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
        try:
            response = requests.post(f"{self.backend_url}/activity", json=data, headers=headers)
            return response.status_code, response.text
        except requests.RequestException as e:
            return None, str(e)

class APICommunicationModule:
    def __init__(self, device_id, backend_url, api_token):
        self.formatter = JSONFormatter(device_id)
        self.sender = SecurePOSTRequests(backend_url, api_token)

    def send_activity_data(self, risk_score, suspicious_keywords, active_app, usage_time):
        data = self.formatter.format_data(risk_score, suspicious_keywords, active_app, usage_time)
        status, response = self.sender.send_data(data)
        return status, response
