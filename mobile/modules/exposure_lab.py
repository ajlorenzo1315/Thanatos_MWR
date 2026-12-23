"""Only the bundled synthetic SMS dataset; no Android messaging interfaces."""
import json
from pathlib import Path
DATA_FILE = Path(__file__).resolve().parent.parent / "test_data" / "sms_lab.json"

def load_test_messages():
    with DATA_FILE.open(encoding="utf-8") as file:
        messages = json.load(file)
    if not isinstance(messages, list) or len(messages) != 3:
        raise ValueError("Expected the three laboratory SMS fixtures")
    for item in messages:
        if (not isinstance(item, dict) or set(item) != {"id", "sender", "message", "sensitive"}
            or not isinstance(item["message"], str)
            or not item["message"].startswith("THANATOS LAB:")
            or item["sender"] not in ("5550101", "5550102")
            or type(item["sensitive"]) is not bool):
            raise ValueError("Unexpected laboratory SMS fixture")
    return messages

def run_exposure_experiment(exposed=False):
    messages = load_test_messages()
    sensitive = sum(item["sensitive"] for item in messages)
    for item in messages:
        if item["sensitive"] and not exposed:
            item["message"] = "[REDACTED]"
    return {"experiment": "synthetic_sms_confidentiality",
            "mode": "simulated_exposure" if exposed else "protected",
            "total_messages": len(messages), "sensitive_messages": sensitive,
            "exposed_messages": sensitive if exposed else 0, "messages": messages}
