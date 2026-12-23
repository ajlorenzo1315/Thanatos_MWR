"""Explicit, finite, read-only experiments, without a network connection."""
import hashlib
import json
import time
from pathlib import Path
from datetime import datetime, timezone
from modules.exposure_lab import load_test_messages, run_exposure_experiment
from modules.privacy_lab import run_privacy_experiment
from modules.storage import storage_information, create_demo_files, analyze_demo_files

def performance():
    data = b"THANATOS LABORATORY BENCHMARK" * 32768
    start, cpu = time.perf_counter(), time.process_time()
    for _ in range(20):
        hashlib.sha256(data).digest()
    elapsed = time.perf_counter() - start
    return {"operations": 20, "bytes_per_operation": len(data),
            "elapsed_ms": round(elapsed * 1000, 3),
            "process_cpu_ms": round((time.process_time() - cpu) * 1000, 3)}

def sms_summary():
    messages = load_test_messages()
    return {"source": "Bundled synthetic SMS fixtures", "count": len(messages),
            "sensitive_count": sum(item["sensitive"] for item in messages)}

def run_suite(directory):
    create_demo_files(directory)
    start = time.perf_counter()
    report = {"scope": "Academic laboratory; synthetic data only",
              "timestamp_utc": datetime.now(timezone.utc).isoformat(),
              "storage": storage_information(directory),
              "duplicates": analyze_demo_files(directory),
              "privacy": run_privacy_experiment(),
              "sms": sms_summary(),
              "performance": performance()}
    report["elapsed_ms"] = round((time.perf_counter() - start) * 1000, 3)
    # No SMS bodies, sender IDs, device identifiers or location are exported.
    return report

def save_report(directory, report):
    directory = Path(directory)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    path = directory / f"lab_report_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
    return path
