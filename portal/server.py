"""Read-only, loopback-only viewer of manually exported laboratory aggregates."""
import html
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

def summary(data):
    if not isinstance(data, dict) or data.get("scope") != SCOPE:
        raise ValueError("Not a laboratory report")
    result = {
        "timestamp_utc": str(data.get("timestamp_utc", ""))[:40],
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

def dashboard(reports):
    sections = []
    for report in reports:
        cards = "".join(
            '<article><small>'+html.escape(key)+'</small><strong>'+
            (html.escape(str(value)) if value is not None else "Pendiente")+'</strong></article>'
            for key, value in report["metrics"].items()
        )
        sections.append(
            "<section><h2>"+html.escape(report["origin"])+"</h2><p>"+
            html.escape(report["timestamp_utc"])+" · "+html.escape(report["state"])+
            "</p><div class='grid'>"+cards+"</div></section>"
        )
    return """<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Thanatos | Informes</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#101923;color:#edf4f6;font:16px system-ui}
main{max-width:1100px;margin:auto;padding:28px}header{background:#19352e;padding:22px;border-radius:16px}
h1{font-size:28px;color:#61d6ae;margin:0}p{color:#b4c6cf;line-height:1.55}section{margin-top:24px}
h2{font-size:19px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}
article{background:#20303e;border:1px solid #334759;border-radius:12px;padding:18px}
small{display:block;color:#a8bed0}strong{display:block;font-size:26px;margin-top:8px}a{color:#61d6ae}
.connection{margin-top:20px;padding:20px;background:#20303e;border:1px solid #334759;border-radius:12px}
button{border:0;border-radius:9px;padding:12px 18px;font:inherit;color:#071b19;background:#61d6ae;cursor:pointer}
#connection-status{min-height:24px;color:#61d6ae}
</style><main><header><h1>THANATOS / MWR</h1>
<p>Informes académicos de seguridad y protección familiar. Consulta local; sin vigilancia ni conexión con el teléfono.</p>
<p>Informes disponibles: """+str(len(reports))+""" · <a href="/api/summary">JSON</a></p></header>"""+(
        "".join(sections) or "<section><p>Añade manualmente un informe de laboratorio a portal/reports/ y recarga.</p></section>"
    )+"""
<section class="connection"><h2>Conexión HTTP local</h2>
<p>Comprueba el estado del servicio de consulta. No envía datos ni órdenes al teléfono.</p>
<button id="verify" type="button">Comprobar conexión</button>
<p id="connection-status" role="status">Pendiente de comprobación.</p></section>
<script>
document.getElementById('verify').addEventListener('click',async()=>{
  const status=document.getElementById('connection-status');
  const button=document.getElementById('verify');
  button.disabled=true; status.textContent='Comprobando...';
  try {
    const health=await fetch('/health',{cache:'no-store'});
    if(!health.ok) throw Error('Servicio no disponible');
    const info=await health.json();
    if(info.status!=='online'||info.mode!=='local_read_only') throw Error('Servicio inesperado');
    const response=await fetch('/api/summary',{cache:'no-store'});
    if(!response.ok) throw Error('Consulta no disponible');
    const reports=await response.json();
    if(!Array.isArray(reports)) throw Error('Respuesta inválida');
    status.textContent='Conectado al portal local · informes disponibles: '+reports.length;
  } catch(error) { status.textContent='No se pudo consultar el servicio.'; }
  finally {button.disabled=false;}
});
</script></main></html>"""

class Handler(BaseHTTPRequestHandler):
    def send_body(self, code, body, content_type):
        payload = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == "/":
            self.send_body(200, dashboard(load_reports()), "text/html; charset=utf-8")
        elif self.path == "/api/summary":
            self.send_body(200, json.dumps(load_reports(), ensure_ascii=False), "application/json")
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
