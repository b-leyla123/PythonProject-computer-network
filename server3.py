# =========================================================
# BACKEND SERVER3

from flask import Flask, jsonify
import time
import random

app = Flask(__name__)

SERVER_NAME = "Backend Server 3"

# =========================================================
# MAIN ROUTE


@app.route("/")

def home():

    # Simulate uneven workload
    processing_time = random.uniform(0.5, 2.0)

    time.sleep(processing_time)

    return jsonify({

        "server": SERVER_NAME,

        "status": "healthy",

        "processing_time": round(processing_time, 2)

    })

# =========================================================
# HEALTH CHECK ROUTE


@app.route("/health")

def health():

    return jsonify({

        "server": SERVER_NAME,

        "health": "OK"

    })

# =========================================================
# START SERVER


if __name__ == "__main__":

    app.run(port=5003)