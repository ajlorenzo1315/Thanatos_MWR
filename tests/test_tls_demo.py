import unittest
from experiments.tls_demo import run

class TLSLabTests(unittest.TestCase):
    def test_fixed_response_and_certificate_validation(self):
        result = run()
        self.assertTrue(result["same_payload"])
        self.assertTrue(result["untrusted_certificate_rejected"])
        self.assertIsNone(result["http"]["tls_version"])
        self.assertIn(result["https"]["tls_version"], ("TLSv1.2", "TLSv1.3"))
        self.assertEqual(result["https"]["status"], 200)
