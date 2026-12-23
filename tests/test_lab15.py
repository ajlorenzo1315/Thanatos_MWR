import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from experiments.crypto.crypto_lab import run, entropy
from experiments.apk_inventory import inventory

class LabTests(unittest.TestCase):
    def test_entropy_constant(self):
        self.assertEqual(entropy(b"a"*100), 0)
    def test_entropy_uniform(self):
        self.assertEqual(entropy(bytes(range(256))), 8)
    def test_crypto(self):
        result = run()
        for key in ("sha256_equal","wrong_key_rejected","tamper_rejected",
                    "different_aad_rejected","different_nonce_changes_ciphertext"):
            self.assertTrue(result[key], key)
        self.assertEqual(result["ciphertext_and_tag_bytes"], result["plaintext_bytes"]+16)
    def test_apk_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"test.apk"
            with ZipFile(path,"w") as archive:
                archive.writestr("AndroidManifest.xml",b"fixture")
                archive.writestr("classes.dex",b"fixture")
                archive.writestr("lib/x86/libtest.so",b"fixture")
            result = inventory(path)
            self.assertTrue(result["has_manifest"])
            self.assertEqual(result["native_abis"], ["x86"])
            self.assertEqual(result["dex_count"], 1)
            self.assertEqual(len(result["sha256"]), 64)
