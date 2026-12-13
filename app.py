
from flask import Flask, render_template, jsonify
import requests
import time
import threading
from concurrent.futures import ThreadPoolExecutor
from prometheus_client import Gauge, Counter, generate_latest
from prometheus_client import CONTENT_TYPE_LATEST

app = Flask(__name__)

WEBSITES = {
    "Google": "https://www.google.com",
    "GitHub": "https://github.com",
    "Python": "https://www.python.org",
    "Example": "https://example.com"
}

MONITOR_INTERVAL = 30

latest_results = []
results_lock = threading.Lock()
monitor_lock = threading.Lock()
monitor_thread = None

website_up = Gauge(
    "cloudpulse_website_up",
    "Website availability",
    ["website"]
)

response_time = Gauge(
    "cloudpulse_response_seconds",
    "Website response time in seconds",
    ["website"]
)

total_checks = Counter(
    "cloudpulse_checks_total",
    "Total website health checks",
    ["website"]
)


def check_website(item):
    name, url = item
    start = time.monotonic()

    try:
        response = requests.get(url, timeout=5)
        elapsed = time.monotonic() - start
        online = 200 <= response.status_code < 400
        status_code = response.status_code

    except requests.RequestException:
        elapsed = time.monotonic() - start
        online = False
        status_code = None

    website_up.labels(website=name).set(int(online))
    response_time.labels(website=name).set(elapsed)
    total_checks.labels(website=name).inc()

    return {
        "name": name,
        "url": url,
        "status": "Online" if online else "Offline",
        "status_code": status_code,
        "response_ms": round(elapsed * 1000, 2)
    }


def refresh_status():
    global latest_results

    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(
            check_website, WEBSITES.items()
        ))

    with results_lock:
        latest_results = results

    return results


def monitor_websites():
    while True:
        try:
            refresh_status()
            app.logger.info("Website monitoring cycle completed")

        except Exception:
            app.logger.exception("Monitoring cycle failed")

        time.sleep(MONITOR_INTERVAL)


def start_monitoring():
    global monitor_thread

    with monitor_lock:
        if monitor_thread is None or not monitor_thread.is_alive():
            monitor_thread = threading.Thread(
                target=monitor_websites,
                daemon=True,
                name="cloudpulse-monitor"
            )
            monitor_thread.start()


@app.route("/")
def dashboard():
    return render_template("index.html")


@app.route("/api/status")
def website_status():
    with results_lock:
        results = list(latest_results)

    if not results:
        results = refresh_status()

    return jsonify(results)


@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {
        "Content-Type": CONTENT_TYPE_LATEST
    }


if __name__ == "__main__":
    start_monitoring()
    app.run(host="0.0.0.0", port=5000)
