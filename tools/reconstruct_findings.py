from __future__ import annotations

import base64
import hashlib
import json
import marshal
import sys
from pathlib import Path
from urllib.parse import urlencode, urlsplit, urlunsplit


def public_modulus(lab_pyc: Path) -> int:
    code = marshal.loads(lab_pyc.read_bytes()[16:])
    integers = [value for value in code.co_consts if isinstance(value, int) and value.bit_length() > 1024]
    if len(integers) != 1:
        raise ValueError(f"Expected one RSA modulus, found {len(integers)}")
    return integers[0]


def main() -> None:
    extracted = Path(sys.argv[1])
    pools = json.loads((extracted / "decoded_string_pools.json").read_text(encoding="utf-8"))
    lab = pools["lab_data"]

    config = {
        lab[0]: lab[8],
        lab[1]: [1, 3, 4, 0, 2],
        lab[2]: lab[9],
        lab[3]: 16384,
        lab[4]: lab[10],
        lab[5]: 1,
        lab[6]: lab[11:16],
        lab[7]: 57,
    }

    catalog = []
    retired_positions = {0, 7, 14, 21, 28, 35, 42, 49, 56, 63, 70, 77, 84, 91, 98}
    for number in range(105):
        start = 16 + number * 3
        catalog.append((lab[start], lab[start + 1], lab[start + 2], number in retired_positions))

    profiles = []
    for offset in range(0, 105, 15):
        rows = catalog[offset : offset + 15]
        profile = {category: value for _, category, value, _ in rows}
        profile["retired_ids"] = [ident for ident, _, _, retired in rows if retired]
        profiles.append(profile)

    config["profile"] = profiles[0]
    config["limits"] = {profiles[0]["config_key"]: config["max_bytes"]}
    config["catalog_digest"] = hashlib.sha256(
        json.dumps(catalog, ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    config["profiles"] = profiles

    restored = []
    for index in config["fragment_order"]:
        packed = base64.b64decode(config["url_fragments"][index], validate=True)
        restored.append(
            bytes(value ^ ((config["url_key"] + pos) & 0xFF) for pos, value in enumerate(packed)).decode(
                "utf-8"
            )
        )
    base_url = "".join(restored)
    parts = urlsplit(base_url)
    query = urlencode({"module": config["profile"]["module"], "version": config["profile"]["version"]})
    resource_url = urlunsplit((parts.scheme, parts.netloc, parts.path + config["resource"], query, ""))

    fixture = extracted / "training-envelope.json"
    blob = fixture.read_bytes()
    envelope = json.loads(blob.decode("utf-8"))
    payload_bytes = base64.b64decode(envelope["payload"], validate=True)
    payload = json.loads(payload_bytes.decode("utf-8"))
    values = payload["values"]
    if payload["operation"] == "histogram":
        operation_result = {str(value): values.count(value) for value in sorted(set(values))}
    else:
        operation_result = {"sum": sum(values)}
    processing = {
        "module": payload["module"],
        "operation": payload["operation"],
        "result": operation_result,
        "budget": 64,
    }

    signature = base64.b64decode(envelope["signature"], validate=True)
    modulus = public_modulus(extracted / "lab_data.pyc")
    digest_info = bytes.fromhex("3031300d060960864801650304020105000420") + hashlib.sha256(payload_bytes).digest()
    expected = b"\x00\x01" + b"\xff" * (256 - len(digest_info) - 3) + b"\x00" + digest_info
    actual = pow(int.from_bytes(signature, "big"), 65537, modulus).to_bytes(256, "big")

    findings = {
        "config": config,
        "catalog_count": len(catalog),
        "selected_profile": profiles[0],
        "base_url": base_url,
        "resource_url": resource_url,
        "fixture_sha256": hashlib.sha256(blob).hexdigest(),
        "fixture_sha256_matches": hashlib.sha256(blob).hexdigest() == lab[331],
        "signature_valid": actual == expected,
        "payload": payload,
        "processing_result": processing,
    }
    target = extracted / "reconstructed_findings.json"
    target.write_text(json.dumps(findings, ensure_ascii=False, indent=2), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
