"""Offline classroom experiment: only a fixed, public demonstration fixture."""
import hashlib
import json
import math
import os
from collections import Counter
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

FIXTURE = b"THANATOS LAB: synthetic storage metric. No personal data.\n" * 100
AAD = b"offline-crypto-lab-v1"

def entropy(data):
    if not data:
        return 0.0
    return -sum((n / len(data)) * math.log2(n / len(data))
                for n in Counter(data).values())

def reject(cipher, nonce, encrypted, aad):
    try:
        cipher.decrypt(nonce, encrypted, aad)
    except InvalidTag:
        return True
    return False

def run():
    cipher = AESGCM(AESGCM.generate_key(bit_length=256))
    encrypt_times, decrypt_times = [], []
    for _ in range(50):
        nonce = os.urandom(12)
        start = perf_counter_ns()
        encrypted = cipher.encrypt(nonce, FIXTURE, AAD)
        encrypt_times.append((perf_counter_ns() - start) / 1e6)
        start = perf_counter_ns()
        decoded = cipher.decrypt(nonce, encrypted, AAD)
        decrypt_times.append((perf_counter_ns() - start) / 1e6)
        assert decoded == FIXTURE
    second = cipher.encrypt(os.urandom(12), FIXTURE, AAD)
    modified = bytes([encrypted[0] ^ 1]) + encrypted[1:]
    return {
        "scope": "Offline fixed-fixture experiment; no network or private input",
        "algorithm": "AES-256-GCM",
        "iterations": 50,
        "plaintext_bytes": len(FIXTURE),
        "ciphertext_and_tag_bytes": len(encrypted),
        "nonce_bytes": len(nonce),
        "entropy_plaintext_bits_per_byte": round(entropy(FIXTURE), 4),
        "entropy_ciphertext_bits_per_byte": round(entropy(encrypted), 4),
        "encrypt_median_ms": round(median(encrypt_times), 6),
        "decrypt_median_ms": round(median(decrypt_times), 6),
        "sha256_equal": hashlib.sha256(decoded).digest() == hashlib.sha256(FIXTURE).digest(),
        "wrong_key_rejected": reject(AESGCM(AESGCM.generate_key(bit_length=256)), nonce, encrypted, AAD),
        "tamper_rejected": reject(cipher, nonce, modified, AAD),
        "different_aad_rejected": reject(cipher, nonce, encrypted, b"wrong"),
        "different_nonce_changes_ciphertext": second != encrypted,
    }

if __name__ == "__main__":
    result = run()
    path = Path(__file__).resolve().parents[2] / "evidence" / "crypto_lab.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
