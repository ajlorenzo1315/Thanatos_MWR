"""Finite, foreground-only experiments; checkpoints contain aggregate results."""
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from modules.integrity_lab import integrity_lab, equivalence_lab
from modules.lab import performance, sms_summary
from modules.storage import create_demo_files, analyze_demo_files, storage_information
from modules.privacy_lab import run_privacy_experiment

SCOPE = "Academic laboratory; synthetic data only"
STEPS = ("storage", "duplicates", "privacy", "sms", "performance", "family_demo", "integrity", "equivalence")

def family_demo():
    """Fixed fictional examples. Does not read browsing/search history."""
    return [
        {"example": "Buscar un libro de matemáticas", "decision": "permitido"},
        {"example": "Buscar una película para toda la familia", "decision": "permitido"},
        {"example": "Solicitar una compra dentro de un juego", "decision": "revisar"},
    ]

def timestamp():
    return datetime.now(timezone.utc).isoformat()

class ReportSession:
    def __init__(self, directory, report_dir):
        self.directory = Path(directory)
        report_dir = Path(report_dir)
        report_dir.mkdir(parents=True, exist_ok=True)
        self.path = report_dir / f"report_{uuid4().hex}.json"
        self.started = time.perf_counter()
        self.index = 0
        self.report = {"scope": SCOPE, "timestamp_utc": timestamp(), "state": "running",
                       "completed_steps": 0, "total_steps": len(STEPS), "events": []}
        self._checkpoint()

    def _checkpoint(self):
        self.report["updated_utc"] = timestamp()
        self.report["elapsed_ms"] = round((time.perf_counter() - self.started) * 1000, 3)
        temp = self.path.with_suffix(".tmp")
        with temp.open("x", encoding="utf-8") as file:
            json.dump(self.report, file, indent=2, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp, self.path)

    def advance(self):
        if self.report["state"] != "running":
            return False
        key = STEPS[self.index]
        try:
            if key == "storage":
                create_demo_files(self.directory)
                result = storage_information(self.directory)
            elif key == "duplicates":
                raw = analyze_demo_files(self.directory)
                result = {k: raw[k] for k in ("files", "total_bytes", "recoverable_bytes")}
                result["groups"] = len(raw["duplicate_groups"])
            elif key == "privacy":
                raw = run_privacy_experiment()
                result = {k: raw[k] for k in ("total", "allowed", "denied")}
            elif key == "sms":
                result = sms_summary()
            elif key == "performance":
                result = performance()
            elif key == "integrity":
                result = integrity_lab()
            elif key == "equivalence":
                result = equivalence_lab()
            else:
                examples = family_demo()
                result = {"example_count": len(examples),
                          "review_count": sum(e["decision"] == "revisar" for e in examples)}
            self.report[key] = result
            self.report["events"].append({"step": key, "status": "ok", "utc": timestamp()})
        except Exception as error:
            self.report["events"].append({"step": key, "status": "error",
                                          "error_type": type(error).__name__, "utc": timestamp()})
        self.index += 1
        self.report["completed_steps"] = self.index
        if self.index == len(STEPS):
            self.report["state"] = ("completed_with_errors" if any(
                e["status"] == "error" for e in self.report["events"]) else "completed")
        self._checkpoint()
        return self.report["state"] == "running"

    def cancel(self):
        if self.report["state"] == "running":
            self.report["state"] = "cancelled"
            self._checkpoint()
