import platform
import os
import sys
import shutil
import json


def get_system_information():

    disk = shutil.disk_usage(os.getcwd())

    return {
        "system": platform.system(),
        "release": platform.release(),
        "architecture": platform.machine(),
        "processor": platform.processor(),
        "logical_cores": os.cpu_count(),
        "python_version": platform.python_version(),
        "python_platform": sys.platform,
        "storage_total_gb": round(
            disk.total / 1024**3, 2
        ),
        "storage_free_gb": round(
            disk.free / 1024**3, 2
        )
    }


if __name__ == "__main__":

    information = get_system_information()

    print(json.dumps(information, indent=4))