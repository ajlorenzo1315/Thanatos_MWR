import json
import tempfile
import unittest
from pathlib import Path
from server import load_reports, dashboard, summary

class PortalTests(unittest.TestCase):
    def test_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(load_reports(tmp), [])
    def test_sanitized_metrics(self):
        data = {"scope": "Academic laboratory; synthetic data only", "state":"completed",
                "sms":{"count":3,"messages":["Private message"]},
                "family_demo":{"example_count":3,"review_count":1}}
        result = summary(data)
        self.assertEqual(result["metrics"]["SMS de prueba (recuento)"], 3)
        self.assertNotIn("Private message", dashboard([result]))
    def test_reject_other_scope(self):
        with self.assertRaises(ValueError):
            summary({"scope":"other"})
    def test_missing_partial_metric(self):
        result = summary({"scope":"Academic laboratory; synthetic data only","state":"running"})
        self.assertIn("Pendiente", dashboard([result]))

    def test_timestamp_is_not_free_text(self):
        result = summary({"scope":"Academic laboratory; synthetic data only",
                          "timestamp_utc":"<script>alert(1)</script>"})
        self.assertEqual(result["timestamp_utc"], "")

    def test_storage_metrics(self):
        result = summary({"scope":"Academic laboratory; synthetic data only",
                          "storage":{"total":1000,"free":200,"percentage":80}})
        self.assertEqual(result["metrics"]["Espacio utilizado (%)"], 80)

    def test_no_report_content_in_html(self):
        result = summary({"scope":"Academic laboratory; synthetic data only",
                          "timestamp_utc":"2026-12-23T12:00:00+00:00"})
        page = dashboard([result])
        self.assertIn("1 informes", page)
        self.assertNotIn(result["timestamp_utc"], page)

    def test_http_routes(self):
        from http.server import HTTPServer
        from threading import Thread
        from urllib.request import build_opener, ProxyHandler, Request
        from urllib.error import HTTPError
        from server import Handler, HOST
        self.assertEqual(HOST, "127.0.0.1")
        server = HTTPServer((HOST, 0), Handler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        opener = build_opener(ProxyHandler({}))
        base = f"http://{HOST}:{server.server_port}"
        for path in ("/", "/dashboard.css", "/dashboard.js", "/health", "/api/summary", "/api/crypto"):
            with opener.open(base+path, timeout=3) as response:
                self.assertEqual(response.status, 200)
                self.assertTrue(response.read())
        with self.assertRaises(HTTPError) as error:
            opener.open(Request(base+"/", data=b"{}", method="POST"), timeout=3)
        self.assertEqual(error.exception.code, 405)

    def test_crypto_allowlist(self):
        from server import load_crypto
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"crypto.json"
            p.write_text(json.dumps({"scope":"Offline fixed-fixture experiment; no network or private input",
                                     "algorithm":"AES-256-GCM","iterations":50,
                                     "entropy_ciphertext_bits_per_byte":99,
                                     "tamper_rejected":True,"private":"secret"}))
            result = load_crypto(p)
            self.assertEqual(result["metrics"]["iterations"],50)
            self.assertIsNone(result["metrics"]["entropy_ciphertext_bits_per_byte"])
            self.assertTrue(result["checks"]["tamper_rejected"])
            self.assertNotIn("secret",json.dumps(result))

    def test_missing_crypto(self):
        from server import load_crypto
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(load_crypto(Path(tmp)/"missing.json"))
