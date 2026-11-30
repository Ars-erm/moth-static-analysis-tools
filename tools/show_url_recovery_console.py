from __future__ import annotations

import base64
import marshal
import sys
import types
import zlib
from pathlib import Path
from urllib.parse import urlencode, urlsplit, urlunsplit


def find_pool(code: types.CodeType) -> tuple[str, ...]:
    pools = [
        value
        for value in code.co_consts
        if isinstance(value, tuple)
        and len(value) > 300
        and all(isinstance(item, str) for item in value)
    ]
    if len(pools) != 1:
        raise ValueError(f"Ожидался один строковый пул, найдено: {len(pools)}")
    return pools[0]


def decode_pool(pool: tuple[str, ...]) -> list[str]:
    decoded = []
    for index, item in enumerate(pool):
        packed = base64.b85decode(item)
        clear = bytes(
            byte ^ ((index * 17 + position + 91) & 0xFF)
            for position, byte in enumerate(packed[::-1])
        )
        decoded.append(zlib.decompress(clear).decode("utf-8"))
    return decoded


def main() -> None:
    pyc_path = Path(sys.argv[1]).resolve()
    code = marshal.loads(pyc_path.read_bytes()[16:])  # чтение code object без exec/import
    strings = decode_pool(find_pool(code))

    fragment_order = [1, 3, 4, 0, 2]
    url_key = 57
    fragments = strings[11:16]
    restored = []

    print("=" * 78)
    print("СТАТИЧЕСКОЕ ВОССТАНОВЛЕНИЕ URL ИЗ lab_data.pyc")
    print("Образец не импортируется и его функции не вызываются")
    print("=" * 78)
    print(f"Источник              : {pyc_path}")
    print(f"Порядок фрагментов    : {fragment_order}")
    print(f"Ключ позиционного XOR : {url_key}")
    print("\nПреобразование фрагментов:")

    for step, index in enumerate(fragment_order, 1):
        packed = base64.b64decode(fragments[index], validate=True)
        clear = bytes(value ^ ((url_key + position) & 0xFF) for position, value in enumerate(packed))
        text = clear.decode("utf-8")
        restored.append(text)
        print(f"  Шаг {step}: fragment[{index}]")
        print(f"    Base64 : {fragments[index]}")
        print(f"    Текст  : {text}")

    base_url = "".join(restored)
    module = strings[30]       # значение категории module в первом профиле
    version = strings[42]      # значение категории version в первом профиле
    resource = strings[10]
    parts = urlsplit(base_url)
    query = urlencode({"module": module, "version": version})
    final_url = urlunsplit((parts.scheme, parts.netloc, parts.path + resource, query, ""))

    print("\nРезультат:")
    print(f"  Базовый URL          : {base_url}")
    print(f"  Модуль               : {module}")
    print(f"  Версия               : {version}")
    print(f"  Имя ресурса          : {resource}")
    print(f"  Полный URL           : {final_url}")
    print("=" * 78)


if __name__ == "__main__":
    main()
