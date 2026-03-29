from flask import Flask, request, jsonify
import requests
import time

app = Flask(__name__)
session = requests.Session()

@app.route('/check', methods=['POST'])
def check_url():
    data = request.json
    url = data.get('url')
    
    try:
        start = time.time()
        response = session.get(url, timeout=10)
        end = time.time()
        
        return jsonify({
            "is_up": response.status_code == 200,
            "status_code": response.status_code,
            "response_time_ms": int((end - start) * 1000)
        })
    except requests.exceptions.RequestException as e:
        print(f"Error checking the URL {url}: {e}")
        return jsonify({
            "is_up": False, 
            "status_code": 0, 
            "response_time_ms": 0,
            "error": str(type(e).__name__)
        })

if __name__ == '__main__':
    app.run(port=5001)