"""Read-only inventory of an APK selected by the analyst. Never executes it."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

def inventory(path):
    path = Path(path)
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    with ZipFile(path) as archive:
        entries = archive.infolist()
        names = [entry.filename for entry in entries]
        abis = sorted({n.split("/")[1] for n in names
                       if n.startswith("lib/") and n.endswith(".so") and len(n.split("/")) >= 3})
        return {
            "filename": path.name, "bytes": path.stat().st_size,
            "sha256": digest.hexdigest(), "entry_count": len(entries),
            "has_manifest": "AndroidManifest.xml" in names,
            "dex_count": sum(n.startswith("classes") and n.endswith(".dex") and "/" not in n for n in names),
            "native_abis": abis,
            "note": "Manifest presence only; permissions and signatures require separate inspection."
        }

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("apk", type=Path)
    args = parser.parse_args()
    print(json.dumps(inventory(args.apk), indent=2))
