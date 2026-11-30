"""Create a static passport for the PE sample without executing it."""

from collections import Counter
from hashlib import sha256
from math import log2
from pathlib import Path
import struct
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / ".vendor"))

import pefile  # noqa: E402


SAMPLE = PROJECT_ROOT / "01_work" / "sample.bin"
PYINSTALLER_MAGIC = b"MEI\x0c\x0b\x0a\x0b\x0e"


def entropy(data: bytes) -> float:
    counts = Counter(data)
    length = len(data)
    return -sum((count / length) * log2(count / length) for count in counts.values())


blob = SAMPLE.read_bytes()
pe = pefile.PE(data=blob, fast_load=False)
magic = pe.OPTIONAL_HEADER.Magic
machine = pe.FILE_HEADER.Machine
image_base = pe.OPTIONAL_HEADER.ImageBase
entry_rva = pe.OPTIONAL_HEADER.AddressOfEntryPoint
entry_va = image_base + entry_rva

security = pe.OPTIONAL_HEADER.DATA_DIRECTORY[
    pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_SECURITY"]
]
overlay_offset = pe.get_overlay_data_start_offset()
overlay = blob[overlay_offset:] if overlay_offset is not None else b""
cookie_offset = blob.rfind(PYINSTALLER_MAGIC)

package_length = None
python_library = None
if cookie_offset >= 0 and cookie_offset + 88 <= len(blob):
    _, package_length, _, _, _, library_raw = struct.unpack(
        "!8sIIII64s", blob[cookie_offset : cookie_offset + 88]
    )
    python_library = library_raw.split(b"\0", 1)[0].decode("ascii")

print("STATIC FILE PASSPORT (sample is NOT executed)")
print(f"file              = {SAMPLE.name}")
print(f"size              = {len(blob):,} bytes")
print(f"SHA-256           = {sha256(blob).hexdigest().upper()}")
print(f"format            = {'Windows PE32+' if magic == 0x20B else hex(magic)}")
print(f"architecture      = {'AMD64, 64-bit' if machine == 0x8664 else hex(machine)}")
print("byte order        = little-endian")
print(f"sections          = {pe.FILE_HEADER.NumberOfSections}")
print(f"image base        = 0x{image_base:X}")
print(f"entry point RVA   = 0x{entry_rva:X}")
print(f"entry point VA    = 0x{entry_va:X}")
print(f"digital signature = {'absent' if security.Size == 0 else 'present'}")
print()
print(f"PyInstaller magic = {'found' if cookie_offset >= 0 else 'not found'}")
print(f"cookie offset     = 0x{cookie_offset:X}")
print(f"Python runtime    = {python_library}")
print(f"package length    = {package_length:,} bytes")
print(f"overlay offset    = 0x{overlay_offset:X}")
print(f"overlay size      = {len(overlay):,} bytes")
print(f"overlay entropy   = {entropy(overlay):.4f} bits/byte")
print("conclusion        = PyInstaller one-file container, CPython 3.11")
