"""Print provenance, size, and SHA-256 for statically extracted objects."""

from hashlib import sha256
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "02_extracted"
PARENT = "01_work/sample.bin"

objects = [
    ("launcher.raw", "PyInstaller extraction"),
    ("launcher.pyc", "launcher.raw + verified CPython 3.11 header"),
    ("lab_data.raw", "PyInstaller PYZ extraction"),
    ("lab_data.pyc", "lab_data.raw + verified CPython 3.11 header"),
    ("loader_model.raw", "PyInstaller PYZ extraction"),
    ("loader_model.pyc", "loader_model.raw + verified CPython 3.11 header"),
    ("training-envelope.json", "PyInstaller extraction"),
]

print("STATIC EXTRACTION MANIFEST")
print(f"parent = {PARENT}")
print()
for number, (name, method) in enumerate(objects, 1):
    path = DIRECTORY / name
    data = path.read_bytes()
    print(f"[{number}] {name}")
    print(f"    size   = {len(data):,} bytes")
    print(f"    SHA256 = {sha256(data).hexdigest().upper()}")
    print(f"    method = {method}")
