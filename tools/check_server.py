"""One-shot HTTP connectivity check of the local read-only laboratory portal."""
import json
from urllib.request import build_opener, ProxyHandler

OPENER = build_opener(ProxyHandler({}))
BASE = "http://127.0.0.1:8080"

def get(path):
    if path not in ("/health", "/api/summary"):
        raise ValueError("Unsupported local query")
    with OPENER.open(BASE + path, timeout=3) as response:
        if response.status != 200:
            raise RuntimeError("Unexpected status")
        if response.geturl() != BASE + path:
            raise RuntimeError("Unexpected redirect")
        payload = response.read(250001)
        if len(payload) > 250000:
            raise ValueError("Response too large")
        return json.loads(payload)

if __name__ == "__main__":
    try:
        health = get("/health")
        if health.get("status") != "online" or health.get("mode") != "local_read_only":
            raise ValueError("Unexpected service")
        summary = get("/api/summary")
        if not isinstance(summary, list):
            raise ValueError("Invalid report summary")
        print("Local portal connected")
        print("Reports available:", len(summary))
    except (OSError, ValueError, RuntimeError) as error:
        print("Local portal unavailable:", type(error).__name__)
        raise SystemExit(1)
