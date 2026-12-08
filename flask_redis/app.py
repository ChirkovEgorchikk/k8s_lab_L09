import os
import socket
import redis
from flask import Flask, make_response

app = Flask(__name__)

APP_VERSION = "v2"

cache = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=6379
)

def get_hit_count():
    return int(cache.get("hits") or 0)

def incr_hit_count():
    return cache.incr("hits")

@app.route("/")
def hello():
    count = incr_hit_count()

    return (
        f"Hello Kubernetes! I have been seen {count} times.\n"
        f"My name is: {socket.gethostname()}\n"
        f"Application version: {APP_VERSION}\n"
    )

@app.route("/metrics")
def metrics():
    metrics_text = (
        "# HELP view_count Flask-Redis-App visit counter\n"
        "# TYPE view_count counter\n"
        f'view_count{{service="Flask-Redis-App"}} {get_hit_count()}\n'
    )

    response = make_response(metrics_text, 200)
    response.headers["Content-Type"] = "text/plain; version=0.0.4"
    return response

@app.route("/health")
def health():
    cache.ping()
    return "OK\n", 200
