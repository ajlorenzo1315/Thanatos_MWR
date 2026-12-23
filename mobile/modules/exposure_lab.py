import json

from pathlib import Path


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "test_data"
    / "sms_lab.json"
)


def load_test_messages():

    with DATA_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def run_exposure_experiment(exposed=False):

    messages = load_test_messages()

    sensitive_count = sum(
        item["sensitive"]
        for item in messages
    )

    for item in messages:

        if item["sensitive"] and not exposed:
            item["message"] = "[REDACTED]"

    return {
        "experiment": "synthetic_sms_confidentiality",
        "mode": (
            "simulated_exposure"
            if exposed else "protected"
        ),
        "total_messages": len(messages),
        "sensitive_messages": sensitive_count,
        "exposed_messages": (
            sensitive_count if exposed else 0
        ),
        "messages": messages
    }