"""Read-only, loopback-only viewer of manually exported laboratory aggregates."""
from datetime import datetime
import json
import math
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

HOST = "127.0.0.1"
PORT = 8080
REPORT_DIR = Path(__file__).resolve().parent / "reports"
SCOPE = "Academic laboratory; synthetic data only"
STATES = {"running", "completed", "cancelled", "completed_with_errors"}
METRICS = (
    ("Espacio total (bytes)", "storage", "total"),
    ("Espacio disponible (bytes)", "storage", "free"),
    ("Espacio utilizado (%)", "storage", "percentage"),
    ("Accesos permitidos (modelo)", "privacy", "allowed"),
    ("Entropía muestra fija (bits/byte)", "integrity", "entropy_bits_per_byte"),
    ("Variantes aritméticas", "equivalence", "variants"),
    ("Entradas por variante", "equivalence", "inputs_per_variant"),
    ("Archivos analizados", "duplicates", "files"),
    ("Grupos duplicados", "duplicates", "groups"),
    ("Bytes recuperables", "duplicates", "recoverable_bytes"),
    ("SMS de prueba (recuento)", "sms", "count"),
    ("CPU del proceso (ms)", "performance", "process_cpu_ms"),
    ("Tiempo de cálculo (ms)", "performance", "elapsed_ms"),
    ("Accesos denegados (modelo)", "privacy", "denied"),
    ("Escenarios familiares ficticios", "family_demo", "example_count"),
    ("Escenarios para revisión", "family_demo", "review_count"),
)

def number(value):
    if type(value) is int and 0 <= value <= 10**18:
        return value
    if type(value) is float and math.isfinite(value) and 0 <= value <= 10**18:
        return value
    return None

def timestamp(value):
    if not isinstance(value, str) or len(value) > 40:
        return ""
    try:
        dt = datetime.fromisoformat(value)
        return dt.isoformat() if dt.tzinfo is not None else ""
    except ValueError:
        return ""

def summary(data):
    if not isinstance(data, dict) or data.get("scope") != SCOPE:
        raise ValueError("Not a laboratory report")
    result = {
        "timestamp_utc": timestamp(data.get("timestamp_utc")),
        "state": data.get("state") if isinstance(data.get("state"), str) and data["state"] in STATES else "unknown",
        "origin": "Desktop example (not Android)" if data.get("origin") == "desktop_demo" else "Manually imported laboratory report",
        "completed_steps": number(data.get("completed_steps")),
        "total_steps": number(data.get("total_steps")),
        "metrics": {},
    }
    for label, section, key in METRICS:
        values = data.get(section)
        result["metrics"][label] = number(values.get(key)) if isinstance(values, dict) else None
    return result

def load_reports(directory=REPORT_DIR):
    reports = []
    for path in sorted(Path(directory).glob("report_*.json"), reverse=True)[:100]:
        try:
            if path.is_symlink() or not path.is_file() or path.stat().st_size > 250000:
                continue
            reports.append(summary(json.loads(path.read_text(encoding="utf-8"))))
        except (OSError, ValueError, TypeError):
            continue
    return reports

CRYPTO_PATH = Path(__file__).resolve().parents[1] / "evidence" / "crypto_lab.json"
CRYPTO_FIELDS = (
    "iterations", "plaintext_bytes", "ciphertext_and_tag_bytes", "nonce_bytes",
    "entropy_plaintext_bits_per_byte", "entropy_ciphertext_bits_per_byte",
    "encrypt_median_ms", "decrypt_median_ms",
)
CHECK_FIELDS = ("sha256_equal", "wrong_key_rejected", "tamper_rejected",
                "different_aad_rejected", "different_nonce_changes_ciphertext")

def load_crypto(path=CRYPTO_PATH):
    try:
        if path.is_symlink() or path.stat().st_size > 32768:
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("scope") != "Offline fixed-fixture experiment; no network or private input" or data.get("algorithm") != "AES-256-GCM":
            return None
        metrics = {k: number(data.get(k)) for k in CRYPTO_FIELDS}
        for k in ("entropy_plaintext_bits_per_byte", "entropy_ciphertext_bits_per_byte"):
            if metrics[k] is not None and metrics[k] > 8:
                metrics[k] = None
        return {"source": "Desktop offline experiment", "algorithm": "AES-256-GCM",
                "metrics": metrics,
                "checks": {k: data.get(k) if type(data.get(k)) is bool else None for k in CHECK_FIELDS}}
    except (OSError, ValueError, TypeError):
        return None

def dashboard(reports):
    # JSON is served separately. No report content is interpolated into HTML.
    template = Path(__file__).with_name("dashboard.html").read_text(encoding="utf-8")
    return template.replace("{{REPORT_COUNT}}", str(len(reports)))

class Handler(BaseHTTPRequestHandler):
    def send_body(self, code, body, content_type):
        payload = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == "/":
            self.send_body(200, dashboard(load_reports()), "text/html; charset=utf-8")
        elif self.path in ("/dashboard.css", "/dashboard.js"):
            path = Path(__file__).with_name(self.path[1:])
            kind = "text/css" if path.suffix == ".css" else "application/javascript"
            self.send_body(200, path.read_text(encoding="utf-8"), kind + "; charset=utf-8")
        elif self.path == "/api/summary":
            self.send_body(200, json.dumps(load_reports(), ensure_ascii=False), "application/json")
        elif self.path == "/api/crypto":
            self.send_body(200, json.dumps(load_crypto(), ensure_ascii=False), "application/json")
        elif self.path == "/health":
            self.send_body(200, '{"status":"online","mode":"local_read_only"}', "application/json")
        else:
            self.send_body(404, '{"error":"Not found"}', "application/json")

    def do_POST(self):
        self.send_body(405, '{"error":"Read-only portal"}', "application/json")

if __name__ == "__main__":
    REPORT_DIR.mkdir(exist_ok=True)
    with HTTPServer((HOST, PORT), Handler) as server:
        print(f"Portal local: http://{HOST}:{PORT}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
