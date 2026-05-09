# LOAD BALANCER CODE


from flask import Flask, jsonify
import requests
import threading
import time

app = Flask(__name__)

# =========================================================
# BACKEND SERVER LIST

servers = [
    {
        "name": "Server 1",
        "url": "http://127.0.0.1:5001",
        "healthy": True,
        "connections": 0,
        "requests_handled": 0
    },

    {
        "name": "Server 2",
        "url": "http://127.0.0.1:5002",
        "healthy": True,
        "connections": 0,
        "requests_handled": 0
    },

    {
        "name": "Server 3",
        "url": "http://127.0.0.1:5003",
        "healthy": True,
        "connections": 0,
        "requests_handled": 0
    }
]

# =========================================================
# GLOBAL VARIABLES

round_robin_index = 0
total_requests = 0
successful_requests = 0
failed_requests = 0

# Choose scheduling algorithm:
# "round_robin"
# "least_connections"

SCHEDULING_POLICY = "least_connections"

# =========================================================
# HEALTH CHECK FUNCTION

def health_check():

    while True:

        for server in servers:

            try:

                response = requests.get(
                    server["url"] + "/health",
                    timeout=2
                )

                if response.status_code == 200:

                    server["healthy"] = True

                else:

                    server["healthy"] = False

            except:

                server["healthy"] = False

        time.sleep(5)

# =========================================================
# ROUND ROBIN ALGORITHM

def round_robin():

    global round_robin_index

    healthy_servers = [
        server for server in servers
        if server["healthy"]
    ]

    if len(healthy_servers) == 0:
        return None

    selected_server = healthy_servers[
        round_robin_index % len(healthy_servers)
    ]

    round_robin_index += 1

    return selected_server

# =========================================================
# LEAST CONNECTIONS ALGORITHM

def least_connections():

    healthy_servers = [
        server for server in servers
        if server["healthy"]
    ]

    if len(healthy_servers) == 0:
        return None

    selected_server = min(
        healthy_servers,
        key=lambda server: server["connections"]
    )

    return selected_server

# =========================================================
# SERVER SELECTION

def choose_server():

    if SCHEDULING_POLICY == "round_robin":

        return round_robin()

    elif SCHEDULING_POLICY == "least_connections":

        return least_connections()

    return None

# =========================================================
# MAIN LOAD BALANCER ROUTE

@app.route("/")

def load_balancer():

    global total_requests
    global successful_requests
    global failed_requests

    total_requests += 1

    server = choose_server()

    if server is None:

        failed_requests += 1

        return jsonify({
            "error": "No healthy backend servers available"
        })

    server["connections"] += 1

    start_time = time.time()

    try:

        response = requests.get(
            server["url"],
            timeout=5
        )

        latency = time.time() - start_time

        server["requests_handled"] += 1

        successful_requests += 1

        data = response.json()

        result = {

            "load_balancer_status": "ACTIVE",

            "selected_policy": SCHEDULING_POLICY,

            "selected_server": server["name"],

            "server_url": server["url"],

            "latency_seconds": round(latency, 4),

            "backend_response": data
        }

    except Exception as e:

        failed_requests += 1

        result = {
            "error": str(e)
        }

    server["connections"] -= 1

    return jsonify(result)

# =========================================================
# SYSTEM STATISTICS

@app.route("/stats")

def stats():

    return jsonify({

        "total_requests": total_requests,

        "successful_requests": successful_requests,

        "failed_requests": failed_requests,

        "policy": SCHEDULING_POLICY,

        "servers": servers
    })

# =========================================================
# START HEALTH CHECK THREAD

health_thread = threading.Thread(
    target=health_check
)

health_thread.daemon = True

health_thread.start()

# =========================================================
# START LOAD BALANCER

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=8080
    )