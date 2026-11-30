"""Restore the base URL from constants recovered by static analysis.

This script does not import, execute, or call any code from the sample.
"""

from base64 import b64decode
from urllib.parse import urlencode, urlsplit, urlunsplit


URL_FRAGMENTS = [
    "FltLVRJIDG81Jy8hKCMzOjBl",
    "UU5PTAcREA==",
    "VFVPVBIOD3Ju",
    "VFVPVBBbWyckb3N0dA==",
    "F19DXVBOUyVvLCYw",
]
FRAGMENT_ORDER = [1, 3, 4, 0, 2]
URL_KEY = 57
RESOURCE = "training-envelope.json"
QUERY_PARAMETERS = {
    "module": "nbx_moth_codec_004",
    "version": "3.0.8-rc0",
}


def decode_fragment(encoded: str) -> str:
    packed = b64decode(encoded, validate=True)
    restored = bytes(
        value ^ ((URL_KEY + position) & 0xFF)
        for position, value in enumerate(packed)
    )
    return restored.decode("utf-8")


print("Static URL reconstruction (sample code is NOT executed)")
print(f"fragment_order = {FRAGMENT_ORDER}")
print(f"url_key        = {URL_KEY}")
print()

restored_fragments = []
for index in FRAGMENT_ORDER:
    fragment = decode_fragment(URL_FRAGMENTS[index])
    restored_fragments.append(fragment)
    print(f"fragment[{index}] -> {fragment!r}")

base_url = "".join(restored_fragments)
parsed = urlsplit(base_url)

print()
print(f"scheme   = {parsed.scheme}")
print(f"hostname = {parsed.hostname}")
print(f"path     = {parsed.path}")
print(f"BASE URL = {base_url}")

query = urlencode(QUERY_PARAMETERS)
full_url = urlunsplit(
    (
        parsed.scheme,
        parsed.netloc,
        parsed.path + RESOURCE,
        query,
        "",
    )
)

print()
print(f"resource = {RESOURCE}")
print(f"module   = {QUERY_PARAMETERS['module']}")
print(f"version  = {QUERY_PARAMETERS['version']}")
print(f"query    = {query}")
print(f"FULL URL = {full_url}")
