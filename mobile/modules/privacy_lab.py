RESOURCES = {
    "own_test_file": {
        "description": "Application laboratory file",
        "authorized": True
    },
    "fictional_private_messages": {
        "description": "Synthetic private conversations",
        "authorized": False
    },
    "fictional_private_image": {
        "description": "Synthetic private image",
        "authorized": False
    },
    "fictional_external_file": {
        "description": "Synthetic external application file",
        "authorized": False
    }
}


def check_access(resource):

    if resource not in RESOURCES:
        return {
            "resource": resource,
            "decision": "DENIED",
            "reason": "Unknown resource"
        }

    information = RESOURCES[resource]

    return {
        "resource": resource,
        "description": information["description"],
        "decision": (
            "ALLOWED"
            if information["authorized"]
            else "DENIED"
        ),
        "reason": (
            "Authorized laboratory resource"
            if information["authorized"]
            else "Access outside authorized scope"
        )
    }


def run_privacy_experiment():

    results = [
        check_access(resource)
        for resource in RESOURCES
    ]

    return {
        "experiment": "least_privilege_simulation",
        "total": len(results),
        "allowed": sum(
            result["decision"] == "ALLOWED"
            for result in results
        ),
        "denied": sum(
            result["decision"] == "DENIED"
            for result in results
        ),
        "results": results
    }
