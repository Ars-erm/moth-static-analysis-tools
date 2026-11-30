"""Statically decode the lab_data.pyc string pool without executing sample code."""

from base64 import b85decode
from pathlib import Path
import sys
from zlib import decompress


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(PROJECT_ROOT / ".vendor"))

from xdis.load import load_module  # noqa: E402


PYC_PATH = PROJECT_ROOT / "02_extracted" / "lab_data.pyc"


def decode_entry(index: int, encoded: str) -> str:
    packed = b85decode(encoded)
    transformed = bytes(
        value ^ ((index * 17 + position + 91) & 0xFF)
        for position, value in enumerate(packed[::-1])
    )
    return decompress(transformed).decode("utf-8")


module_code = load_module(str(PYC_PATH))[3]
pool = next(
    value
    for value in module_code.co_consts
    if isinstance(value, tuple)
    and len(value) > 300
    and all(isinstance(item, str) for item in value)
)
decoded = [decode_entry(index, value) for index, value in enumerate(pool)]

print("Static PYC string-pool decoding (sample code is NOT executed)")
print(f"source          = {PYC_PATH.name}")
print(f"decoded strings = {len(decoded)}")
print("algorithm       = Base85 -> reverse -> positional XOR -> zlib -> UTF-8")
print()
print("CONFIGURATION")
print(f"approved_campaign = {decoded[8]}")
print(f"key_id            = {decoded[9]}")
print(f"resource          = {decoded[10]}")
print("schema            = 1")
print("max_bytes         = 16384")
print("fragment_order    = [1, 3, 4, 0, 2]")
print("url_key           = 57")
print()
print("FIRST PROFILE: 15 CATEGORIES")
for offset in range(16, 61, 3):
    ident, category, value = decoded[offset : offset + 3]
    print(f"{ident:<9} {category:<12} {value}")
