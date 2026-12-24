import unittest
from modules.integrity_lab import integrity_lab, equivalence_lab, entropy

class IntegrityTests(unittest.TestCase):
    def test_hash_and_hmac(self):
        r=integrity_lab()
        self.assertTrue(r["hash_changes"])
        self.assertTrue(r["hmac_valid"])
        self.assertTrue(r["hmac_tamper_rejected"])
        self.assertEqual(len(r["sha256"]),64)
        self.assertNotIn("key",r)
    def test_equivalence(self):
        r=equivalence_lab()
        self.assertTrue(r["passed"])
        self.assertEqual(r["inputs_per_variant"],2001)
    def test_entropy(self):
        self.assertEqual(entropy(bytes(range(256))),8)
