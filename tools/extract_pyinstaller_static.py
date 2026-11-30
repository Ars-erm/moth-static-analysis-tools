from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from PyInstaller.archive.readers import CArchiveReader
from xdis.magics import by_version


def write_pyc(path: Path, marshaled_code: bytes, version: str = "3.11") -> None:
    # PEP 552 timestamp-based header: magic, flags, timestamp, source size.
    header = by_version[version] + (b"\x00" * 12)
    path.write_bytes(header + marshaled_code)


def record(path: Path) -> dict[str, object]:
    data = path.read_bytes()
    return {
        "path": str(path),
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest().upper(),
    }


def main() -> None:
    source = Path(sys.argv[1])
    output = Path(sys.argv[2])
    output.mkdir(parents=True, exist_ok=True)

    archive = CArchiveReader(str(source))
    manifest: list[dict[str, object]] = []

    for name in ("launcher", "training-envelope.json"):
        data = archive.extract(name)
        if name == "launcher":
            target = output / "launcher.pyc"
            write_pyc(target, data)
        else:
            target = output / name
            target.write_bytes(data)
        manifest.append(record(target))

    pyz = archive.open_embedded_archive("PYZ-00.pyz")
    for name in ("lab_data", "loader_model"):
        data = pyz.extract(name, raw=True)
        target = output / f"{name}.pyc"
        write_pyc(target, data)
        manifest.append(record(target))

    (output / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
