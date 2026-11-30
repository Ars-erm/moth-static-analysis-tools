from __future__ import annotations

import hashlib
import math
import sys
from collections import Counter
from pathlib import Path

import pefile
from PyInstaller.archive.readers import CArchiveReader


def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = Counter(data)
    size = len(data)
    return -sum((count / size) * math.log2(count / size) for count in counts.values())


def main() -> None:
    path = Path(sys.argv[1]).resolve()
    data = path.read_bytes()
    pe = pefile.PE(data=data, fast_load=False)

    machine = {0x8664: "AMD64", 0x14C: "I386", 0xAA64: "ARM64"}.get(
        pe.FILE_HEADER.Machine, hex(pe.FILE_HEADER.Machine)
    )
    bitness = 64 if pe.PE_TYPE == pefile.OPTIONAL_HEADER_MAGIC_PE_PLUS else 32
    image_base = pe.OPTIONAL_HEADER.ImageBase
    entry_rva = pe.OPTIONAL_HEADER.AddressOfEntryPoint
    overlay_offset = pe.get_overlay_data_start_offset()
    overlay_size = len(data) - overlay_offset if overlay_offset is not None else 0

    archive = CArchiveReader(str(path))
    names = list(archive.toc)
    runtime = next((name for name in names if name.lower().startswith("python") and name.lower().endswith(".dll")), "не найден")
    has_pyz = "PYZ-00.pyz" in names

    print("=" * 72)
    print("ПАСПОРТ ИССЛЕДУЕМОГО ФАЙЛА")
    print("=" * 72)
    print(f"Файл                 : {path.name}")
    print(f"Полный путь           : {path}")
    print(f"Размер                : {len(data):,} байт".replace(",", " "))
    print(f"SHA-256               : {hashlib.sha256(data).hexdigest().upper()}")
    print(f"Формат                : Windows PE{'32+' if bitness == 64 else '32'}")
    print(f"Архитектура           : {machine}, {bitness} бита")
    print(f"ImageBase             : 0x{image_base:X}")
    print(f"Точка входа RVA       : 0x{entry_rva:X}")
    print(f"Точка входа VA        : 0x{image_base + entry_rva:X}")
    print(f"Секций                : {len(pe.sections)}")
    print(f"PyInstaller CArchive  : подтверждён")
    print(f"PYZ-архив             : {'найден' if has_pyz else 'не найден'}")
    print(f"Python runtime        : {runtime}")
    print(f"Размер overlay        : {overlay_size:,} байт".replace(",", " "))
    if overlay_offset is not None:
        print(f"Энтропия overlay      : {entropy(data[overlay_offset:]):.4f} бит/байт")

    print("\nСекции PE:")
    print(f"{'Имя':<10} {'RVA':>12} {'Raw offset':>14} {'Raw size':>12} {'Entropy':>10}")
    for section in pe.sections:
        name = section.Name.rstrip(b"\0").decode("ascii", "replace")
        raw = section.get_data()
        print(
            f"{name:<10} 0x{section.VirtualAddress:08X} "
            f"0x{section.PointerToRawData:08X} {section.SizeOfRawData:12d} {entropy(raw):10.4f}"
        )

    print("\nКлючевые элементы PyInstaller:")
    for name in ("launcher", "python311.dll", "training-envelope.json", "PYZ-00.pyz"):
        print(f"  [{'+' if name in names else '-'}] {name}")
    print("=" * 72)


if __name__ == "__main__":
    main()
