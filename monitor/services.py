import requests
from django.conf import settings

class UptimeCheckerService:
    """
    Service Layer communicates with Flask service.
    """
    FLASK_URL = "http://localhost:5001/check"

    @staticmethod
    def ping_website(url):
        try:
            response = requests.post(UptimeCheckerService.FLASK_URL, json={"url": url}, timeout=15)
            if response.status_code == 200:
                return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Communications error with Flask: {e}")
        
        return {"is_up": False, "status_code": 0, "response_time_ms": 0}