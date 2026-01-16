from flask import Flask, request, jsonify
from datetime import datetime
import json
import os

app = Flask(__name__)

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "attacks.log")

os.makedirs(LOG_DIR, exist_ok=True)

def get_client_ip():
    if request.headers.get("X-Forwarded-For"):
        return request.headers.get("X-Forwarded-For").split(",")[0]
    return request.remote_addr

@app.before_request
def log_request():
    data = {
        "time": datetime.utcnow().isoformat(),
        "ip": get_client_ip(),
        "method": request.method,
        "path": request.path,
        "full_url": request.url,
        "headers": dict(request.headers),
        "query_params": request.args.to_dict(),
        "body": request.get_data(as_text=True),
        "user_agent": request.headers.get("User-Agent")
    }

    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(data) + "\n")

@app.route("/", defaults={"path": ""}, methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
@app.route("/<path:path>", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
def catch_all(path):
    return jsonify({
        "status": "logged",
        "message": "Your request has been recorded"
    }), 200

@app.route("/dashboard")
def dashboard():
    logs = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            for line in f.readlines()[-50:]:
                logs.append(json.loads(line))
    return jsonify(logs)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
