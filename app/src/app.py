import os
import time

from flask import Flask, Response, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from src.routes.backend import backend_routes
from src.routes.frontend import frontend_routes
from src.services.health import get_health_status

app = Flask(__name__)

APP_NAME = os.environ.get("APP_NAME", "platform")
POD_NAMESPACE = os.environ.get("POD_NAMESPACE", "production")

REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["status", "app", "namespace"],
)
LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["app", "namespace"],
)

app.register_blueprint(frontend_routes)
app.register_blueprint(backend_routes)


@app.before_request
def start_timer():
    request.environ["request_start"] = time.perf_counter()


@app.after_request
def record_metrics(response):
    if request.path == "/metrics":
        return response
    started = request.environ.get("request_start")
    if started is None:
        return response
    LATENCY.labels(APP_NAME, POD_NAMESPACE).observe(time.perf_counter() - started)
    REQUESTS.labels(str(response.status_code), APP_NAME, POD_NAMESPACE).inc()
    return response


@app.route("/health")
def health():
    return get_health_status(), 200


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
