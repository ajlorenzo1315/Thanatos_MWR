"""Finite local teaching demo. Two loopback listeners serve one fixed public string.
No uploads, arbitrary endpoints, phone integration, or external network access."""
import hashlib
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import ssl
import subprocess
import tempfile
from threading import Thread
from time import perf_counter_ns

BODY = b"THANATOS fixed public TLS demonstration"

class FixedHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/demo":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(BODY)))
        self.end_headers()
        self.wfile.write(BODY)

    def log_message(self, *_):
        pass

def request(server, context=None):
    if context is None:
        conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=3)
    else:
        conn = http.client.HTTPSConnection("127.0.0.1", server.server_port,
                                           context=context, timeout=3)
    try:
        start = perf_counter_ns()
        conn.connect()
        tls_version = conn.sock.version() if context is not None else None
        cipher = conn.sock.cipher()[0] if context is not None else None
        conn.request("GET", "/demo")
        response = conn.getresponse()
        data = response.read(1024)
        elapsed = (perf_counter_ns()-start)/1e6
        if response.status != 200 or data != BODY:
            raise RuntimeError("Unexpected fixed response")
        return {"status": response.status, "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "elapsed_ms": round(elapsed, 6), "tls_version": tls_version,
                "cipher": cipher}
    finally:
        conn.close()

def run():
    with tempfile.TemporaryDirectory() as tmp:
        cert, key = Path(tmp)/"cert.pem", Path(tmp)/"key.pem"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048",
                        "-nodes", "-days", "1", "-subj", "/CN=localhost",
                        "-addext", "subjectAltName=IP:127.0.0.1",
                        "-keyout", str(key), "-out", str(cert)],
                       check=True, capture_output=True, timeout=30)
        server_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        server_ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        server_ctx.load_cert_chain(cert, key)
        client_ctx = ssl.create_default_context(cafile=str(cert))
        with HTTPServer(("127.0.0.1", 0), FixedHandler) as plain, HTTPServer(("127.0.0.1", 0), FixedHandler) as secure:
            secure.socket = server_ctx.wrap_socket(secure.socket, server_side=True)
            servers = [plain, secure]
            threads = [Thread(target=s.serve_forever, kwargs={"poll_interval":0.05}, daemon=True) for s in servers]
            for t in threads:
                t.start()
            try:
                http_result = request(plain)
                https_result = request(secure, client_ctx)
                untrusted_rejected = False
                try:
                    request(secure, ssl.create_default_context())
                except ssl.SSLCertVerificationError:
                    untrusted_rejected = True
                return {"scope":"Separate desktop loopback GET demo; fixed public reply",
                        "http":http_result, "https":https_result,
                        "same_payload": http_result["sha256"] == https_result["sha256"],
                        "untrusted_certificate_rejected": untrusted_rejected}
            finally:
                for s in servers:
                    s.shutdown()
                for t in threads:
                    t.join(timeout=3)

if __name__ == "__main__":
    result = run()
    output = Path(__file__).resolve().parents[1]/"evidence"/"tls_demo.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
