from __future__ import annotations

import argparse
from pathlib import Path


CPYTHON_311_MAGIC = bytes.fromhex("a70d0d0a")
PEP_552_HEADER = CPYTHON_311_MAGIC + (b"\x00" * 12)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Добавляет PEP 552 заголовок CPython 3.11 к raw code object без его выполнения."
    )
    parser.add_argument("input", type=Path, help="Извлечённый raw code object")
    parser.add_argument("output", type=Path, help="Выходной файл PYC")
    args = parser.parse_args()

    raw = args.input.read_bytes()
    args.output.write_bytes(PEP_552_HEADER + raw)

    print(f"Источник      : {args.input}")
    print(f"Размер raw    : {len(raw)} байт")
    print(f"Magic 3.11    : {CPYTHON_311_MAGIC.hex(' ')}")
    print(f"Заголовок     : {len(PEP_552_HEADER)} байт")
    print(f"Результат     : {args.output}")
    print(f"Размер PYC    : {args.output.stat().st_size} байт")


if __name__ == "__main__":
    main()
