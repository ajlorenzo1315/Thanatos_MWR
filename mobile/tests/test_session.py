import json
import tempfile
import unittest
from pathlib import Path
from modules.session import ReportSession, STEPS, family_demo

class SessionTests(unittest.TestCase):
    def test_partial_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            session = ReportSession(root/"samples", root/"reports")
            self.assertEqual(json.loads(session.path.read_text())["completed_steps"], 0)
            session.advance()
            saved = json.loads(session.path.read_text())
            self.assertEqual(saved["completed_steps"], 1)
            self.assertEqual(saved["state"], "running")
            self.assertIn("storage", saved)

    def test_full_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            session = ReportSession(root/"samples", root/"reports")
            for _ in STEPS:
                session.advance()
            saved = json.loads(session.path.read_text())
            self.assertEqual(saved["state"], "completed")
            self.assertEqual(saved["completed_steps"], len(STEPS))
            self.assertEqual(saved["sms"]["count"], 3)
            for forbidden in ("4821", "DEMO-001", "5550101"):
                self.assertNotIn(forbidden, session.path.read_text())
            self.assertFalse(session.advance())

    def test_cancel_stops_future_steps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            session = ReportSession(root/"samples", root/"reports")
            session.advance()
            session.cancel()
            self.assertFalse(session.advance())
            saved = json.loads(session.path.read_text())
            self.assertEqual(saved["state"], "cancelled")
            self.assertEqual(saved["completed_steps"], 1)
            self.assertNotIn("sms", saved)

    def test_family_examples_are_fixed(self):
        self.assertEqual(len(family_demo()), 3)
        self.assertEqual(sum(r["decision"] == "revisar" for r in family_demo()), 1)
