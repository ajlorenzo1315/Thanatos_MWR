import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from modules.storage import create_demo_files, analyze_demo_files, compress_demo_files
from modules.exposure_lab import load_test_messages, run_exposure_experiment
from modules.lab import run_suite, save_report

class IntegrationTests(unittest.TestCase):
    def test_sms_dataset(self):
        self.assertEqual(len(load_test_messages()), 3)
        self.assertEqual(run_exposure_experiment(False)["exposed_messages"], 0)
        self.assertEqual(run_exposure_experiment(True)["exposed_messages"], 2)

    def test_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            create_demo_files(tmp)
            result = analyze_demo_files(tmp)
            self.assertEqual(result["files"], 5)
            self.assertEqual(len(result["duplicate_groups"]), 2)
            self.assertEqual(result["recoverable_bytes"], 56)

    def test_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            create_demo_files(tmp)
            result = compress_demo_files(tmp)
            with zipfile.ZipFile(Path(tmp) / result["archive"]) as z:
                self.assertEqual(len(z.namelist()), 5)
                self.assertIsNone(z.testzip())
            self.assertEqual(len(list(Path(tmp).glob("document_*.txt"))), 5)

    def test_reject_modified_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            create_demo_files(tmp)
            (Path(tmp) / "document_01.txt").write_text("modified")
            with self.assertRaises(ValueError):
                analyze_demo_files(tmp)

    def test_summary_does_not_export_message_bodies(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = run_suite(tmp)
            path = save_report(tmp, report)
            text = path.read_text()
            self.assertEqual(json.loads(text)["sms"]["count"], 3)
            for forbidden in ("4821", "DEMO-001", "5550101"):
                self.assertNotIn(forbidden, text)
