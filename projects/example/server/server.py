from flask import Flask, jsonify
from flask import request
import hmac
import hashlib
import base64
import time
import os
import signal
from flask import after_this_request

app = Flask(__name__)

@app.route('/')
def index():
    return jsonify({"message": "Server is running!"})

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"}), 200

@app.route('/stop', methods=['POST'])
def stop():
    response = jsonify({"message": "Server is shutting down..."})
    # Use Flask's after_this_request to schedule shutdown after response
    @after_this_request
    def after_response(response):
        os.kill(os.getpid(), signal.SIGINT)
        return response
    return response, 200

@app.route('/sign', methods=['POST'])
def sign():
    # Check if timing is enabled
    record_time = False
    try:
        with open("/tmp/time_enable", "r") as f:
            if f.read().strip() == "1":
                record_time = True
    except FileNotFoundError:
        pass

    # Record start time
    if record_time:
        start_time = time.time()

    # Extract POST request
    content = request.get_json()
    key = content.get('key')
    data = content.get('data')

    if not key or not data:
        return jsonify({"error": "Missing key or data"}), 400

    # Compute HMAC signature
    time.sleep(0.1)  # Simulate some processing delay
    key_bytes = key.encode('utf-8')
    data_bytes = data.encode('utf-8')
    signature = hmac.new(key_bytes, data_bytes, hashlib.sha256).digest()
    signature_b64 = base64.b64encode(signature).decode('utf-8')

    message = jsonify({"signature": signature_b64})

    # Measure end time and compute duration
    if record_time:
        end_time = time.time()
        computation_time = end_time - start_time

        with open("/tmp/time.out", "w") as f:
            f.write(f"{computation_time}\n")

    return message