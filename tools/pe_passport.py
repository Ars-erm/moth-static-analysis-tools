from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

import pefile


def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = Counter(data)
    total = len(data)
    return -sum((count / total) * math.log2(count / total) for count in counts.values())


def main() -> None:
    path = Path(sys.argv[1])
    data = path.read_bytes()
    pe = pefile.PE(data=data, fast_load=False)
    machine_names = {
        pefile.MACHINE_TYPE.get("IMAGE_FILE_MACHINE_AMD64"): "AMD64",
        pefile.MACHINE_TYPE.get("IMAGE_FILE_MACHINE_I386"): "I386",
        pefile.MACHINE_TYPE.get("IMAGE_FILE_MACHINE_ARM64"): "ARM64",
    }
    sections = []
    for section in pe.sections:
        raw = section.get_data()
        sections.append(
            {
                "name": section.Name.rstrip(b"\x00").decode("ascii", "replace"),
                "virtual_address": hex(section.VirtualAddress),
                "virtual_size": section.Misc_VirtualSize,
                "raw_offset": hex(section.PointerToRawData),
                "raw_size": section.SizeOfRawData,
                "entropy": round(entropy(raw), 4),
                "characteristics": hex(section.Characteristics),
            }
        )
    imports = {}
    for entry in getattr(pe, "DIRECTORY_ENTRY_IMPORT", []):
        dll = entry.dll.decode("ascii", "replace")
        imports[dll] = [
            imp.name.decode("ascii", "replace") if imp.name else f"ordinal:{imp.ordinal}"
            for imp in entry.imports
        ]
    overlay_offset = pe.get_overlay_data_start_offset()
    result = {
        "path": str(path),
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest().upper(),
        "machine": machine_names.get(pe.FILE_HEADER.Machine, hex(pe.FILE_HEADER.Machine)),
        "is_64bit": pe.PE_TYPE == pefile.OPTIONAL_HEADER_MAGIC_PE_PLUS,
        "timestamp": pe.FILE_HEADER.TimeDateStamp,
        "image_base": hex(pe.OPTIONAL_HEADER.ImageBase),
        "entry_rva": hex(pe.OPTIONAL_HEADER.AddressOfEntryPoint),
        "entry_va": hex(pe.OPTIONAL_HEADER.ImageBase + pe.OPTIONAL_HEADER.AddressOfEntryPoint),
        "subsystem": pe.OPTIONAL_HEADER.Subsystem,
        "dll_characteristics": hex(pe.OPTIONAL_HEADER.DllCharacteristics),
        "sections": sections,
        "imports": imports,
        "overlay_offset": overlay_offset,
        "overlay_size": len(data) - overlay_offset if overlay_offset is not None else 0,
        "overlay_entropy": round(entropy(data[overlay_offset:]), 4) if overlay_offset is not None else 0,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
