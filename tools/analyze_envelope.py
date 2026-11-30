"""Inspect the extracted training envelope as data, without executing the sample."""

from base64 import b64decode
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path


ENVELOPE_PATH = (
    Path(__file__).resolve().parents[1]
    / "02_extracted"
    / "training-envelope.json"
)
EXPECTED_SHA256 = "f38340a4f939d7588ac15700c2e529dbb2634772678dc0b255a63fa33d487034"


blob = ENVELOPE_PATH.read_bytes()
actual_sha256 = sha256(blob).hexdigest()
envelope = json.loads(blob.decode("utf-8"))
payload_bytes = b64decode(envelope["payload"], validate=True)
payload = json.loads(payload_bytes.decode("utf-8"))

values = payload["values"]
histogram = dict(sorted(Counter(values).items()))

print("Static envelope analysis (sample code is NOT executed)")
print(f"file            = {ENVELOPE_PATH.name}")
print(f"size            = {len(blob)} bytes")
print(f"expected SHA256 = {EXPECTED_SHA256}")
print(f"actual SHA256   = {actual_sha256}")
print(f"SHA256 match    = {actual_sha256 == EXPECTED_SHA256}")
print()
print(f"algorithm       = {envelope['algorithm']}")
print(f"key_id          = {envelope['key_id']}")
print(f"signature bytes = {len(b64decode(envelope['signature'], validate=True))}")
print()
print(f"type            = {payload['type']}")
print(f"schema          = {payload['schema']}")
print(f"module          = {payload['module']}")
print(f"campaign        = {payload['campaign']}")
print(f"operation       = {payload['operation']}")
print(f"values          = {values}")
print(f"histogram       = {histogram}")
