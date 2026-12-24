"""Fixed-fixture integrity and equivalence exercises. No input, network or file access."""
import hashlib
import hmac
import math
import secrets
from collections import Counter

FIXTURE = b"Public academic sample: five synthetic documents." * 16

def entropy(data):
    if not data:
        return 0.0
    return -sum((n/len(data))*math.log2(n/len(data)) for n in Counter(data).values())

def integrity_lab():
    key = secrets.token_bytes(32)
    tag = hmac.digest(key, FIXTURE, "sha256")
    changed = FIXTURE + b"!"
    return {
        "source": "fixed public classroom sample",
        "bytes": len(FIXTURE),
        "entropy_bits_per_byte": round(entropy(FIXTURE), 4),
        "sha256": hashlib.sha256(FIXTURE).hexdigest(),
        "hash_changes": hashlib.sha256(FIXTURE).digest() != hashlib.sha256(changed).digest(),
        "hmac_valid": hmac.compare_digest(tag, hmac.digest(key, FIXTURE, "sha256")),
        "hmac_tamper_rejected": not hmac.compare_digest(tag, hmac.digest(key, changed, "sha256")),
    }

def equivalence_lab():
    variants = (lambda x: x*2, lambda x: x+x, lambda x: x*3-x)
    return {"scope": "Fixed arithmetic expressions only",
            "variants": 3, "inputs_per_variant": 2001,
            "passed": all(f(x) == 2*x for f in variants for x in range(-1000,1001))}

def android_aes_selftest():
    """Known-answer test only: AES-128-GCM, empty message, fixed public vector.
    Not a data encryption feature. Never reuse this key/nonce for production."""
    from kivy.utils import platform
    if platform != "android":
        return {"available": False, "reason": "Android provider required"}
    from jnius import autoclass
    Base64 = autoclass("android.util.Base64")
    Cipher = autoclass("javax.crypto.Cipher")
    SecretKeySpec = autoclass("javax.crypto.spec.SecretKeySpec")
    GCMParameterSpec = autoclass("javax.crypto.spec.GCMParameterSpec")
    # NIST-style public zero-key/zero-IV empty-message test vector.
    key = Base64.decode("AAAAAAAAAAAAAAAAAAAAAA==", 2)
    nonce = Base64.decode("AAAAAAAAAAAAAAAA", 2)
    cipher = Cipher.getInstance("AES/GCM/NoPadding")
    cipher.init(1, SecretKeySpec(key, "AES"), GCMParameterSpec(128, nonce))
    output = cipher.doFinal()
    tag = bytes(int(v) & 255 for v in output).hex()
    return {"available": True, "algorithm": "AES-128-GCM",
            "source": "fixed empty-message known-answer test",
            "tag_matches": tag == "58e2fccefa7e3061367f1d57a4e7455a"}
