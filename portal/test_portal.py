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
