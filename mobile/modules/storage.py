"""Operations limited to the five application-owned synthetic documents."""
from pathlib import Path
import hashlib
import shutil
import zipfile

FIXTURES = {
    "document_01.txt": "Thanatos laboratory sample A",
    "document_02.txt": "Thanatos laboratory sample A",
    "document_03.txt": "Thanatos laboratory sample B",
    "document_04.txt": "Thanatos laboratory sample B",
    "document_05.txt": "Unique laboratory document",
}

def storage_information(directory):
    usage = shutil.disk_usage(directory)
    return dict(total=usage.total, used=usage.used, free=usage.free,
                percentage=round(usage.used / usage.total * 100, 2))

def create_demo_files(directory):
    directory = Path(directory)
    if directory.is_symlink():
        raise ValueError("Invalid laboratory directory")
    directory.mkdir(parents=True, exist_ok=True)
    for name, content in FIXTURES.items():
        path = directory / name
        if path.is_symlink():
            raise ValueError("Symbolic link in laboratory folder")
        if not path.exists():
            with path.open("x", encoding="utf-8") as file:
                file.write(content)

def _verified_data(directory):
    directory = Path(directory)
    if directory.is_symlink():
        raise ValueError("Invalid laboratory directory")
    for name, content in FIXTURES.items():
        path = directory / name
        expected = content.encode("utf-8")
        if path.is_symlink() or not path.is_file():
            raise ValueError("Missing or invalid fixture: " + name)
        if path.stat().st_size != len(expected):
            raise ValueError("Modified fixture: " + name)
        if path.read_bytes() != expected:
            raise ValueError("Modified fixture: " + name)
        yield name, expected

def analyze_demo_files(directory):
    groups = {}
    total = 0
    for name, data in _verified_data(directory):
        total += len(data)
        groups.setdefault(hashlib.sha256(data).hexdigest(), []).append(
            {"name": name, "size": len(data)})
    duplicates = [group for group in groups.values() if len(group) > 1]
    return {"files": len(FIXTURES), "total_bytes": total,
            "duplicate_groups": duplicates,
            "recoverable_bytes": sum(item["size"] for group in duplicates
                                     for item in group[1:])}

def compress_demo_files(directory):
    directory = Path(directory)
    verified = list(_verified_data(directory))
    destination = directory / "demo_archive.zip"
    if destination.exists() or destination.is_symlink():
        destination = directory / "demo_archive_next.zip"
    if destination.exists() or destination.is_symlink():
        raise ValueError("Two archives already exist; originals preserved.")
    with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in verified:
            archive.writestr(name, data)
    with zipfile.ZipFile(destination) as archive:
        if archive.testzip() is not None:
            raise ValueError("Archive verification failed")
    return {"archive": destination.name, "archive_bytes": destination.stat().st_size,
            "original_bytes": sum(len(data) for _, data in verified),
            "files": len(verified), "verified": True}
