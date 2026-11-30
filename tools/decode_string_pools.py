from __future__ import annotations

import base64
import json
import marshal
import sys
import types
import zlib
from pathlib import Path


def load_code(path: Path) -> types.CodeType:
    return marshal.loads(path.read_bytes()[16:])


def find_string_pool(code: types.CodeType) -> tuple[str, ...]:
    pools = [
        value
        for value in code.co_consts
        if isinstance(value, tuple)
        and len(value) > 20
        and all(isinstance(item, str) for item in value)
    ]
    if len(pools) != 1:
        raise ValueError(f"Expected one encoded string pool, found {len(pools)}")
    return pools[0]


def decode_pool(pool: tuple[str, ...], multiplier: int, bias: int) -> list[str]:
    result = []
    for index, item in enumerate(pool):
        encoded = base64.b85decode(item)
        clear = bytes(
            byte ^ ((index * multiplier + offset + bias) & 0xFF)
            for offset, byte in enumerate(encoded[::-1])
        )
        result.append(zlib.decompress(clear).decode("utf-8"))
    return result


def main() -> None:
    output_dir = Path(sys.argv[1])
    lab_code = load_code(output_dir / "lab_data.pyc")
    loader_code = load_code(output_dir / "loader_model.pyc")
    # Constants are taken directly from the disassembled generator expressions.
    decoded = {
        "lab_data": decode_pool(find_string_pool(lab_code), multiplier=17, bias=91),
        "loader_model": decode_pool(find_string_pool(loader_code), multiplier=17, bias=91),
    }
    target = output_dir / "decoded_string_pools.json"
    target.write_text(json.dumps(decoded, ensure_ascii=False, indent=2), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
