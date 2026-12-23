import shutil
import hashlib

from pathlib import Path


def storage_information(directory):

    usage = shutil.disk_usage(directory)

    return {
        "total": usage.total,
        "used": usage.used,
        "free": usage.free,
        "percentage": round(
            usage.used / usage.total * 100, 2
        )
    }


def file_hash(path):

    digest = hashlib.sha256()

    with path.open("rb") as file:

        for block in iter(lambda: file.read(65536), b""):
            digest.update(block)

    return digest.hexdigest()


def create_demo_files(directory):

    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)

    files = {
        "document_01.txt": "Thanatos laboratory sample A",
        "document_02.txt": "Thanatos laboratory sample A",
        "document_03.txt": "Thanatos laboratory sample B",
        "document_04.txt": "Thanatos laboratory sample B",
        "document_05.txt": "Unique laboratory document"
    }

    for name, content in files.items():

        path = directory / name

        if not path.exists():
            path.write_text(content, encoding="utf-8")


def analyze_demo_files(directory):

    groups = {}
    total_size = 0
    file_count = 0

    for path in sorted(Path(directory).glob("document_*.txt")):

        if not path.is_file() or path.is_symlink():
            continue

        size = path.stat().st_size
        digest = file_hash(path)

        total_size += size
        file_count += 1

        groups.setdefault(digest, []).append({
            "name": path.name,
            "size": size
        })

    duplicates = [
        files for files in groups.values()
        if len(files) > 1
    ]

    recoverable_bytes = sum(
        item["size"]
        for group in duplicates
        for item in group[1:]
    )

    return {
        "files": file_count,
        "total_bytes": total_size,
        "duplicate_groups": duplicates,
        "recoverable_bytes": recoverable_bytes
    }
