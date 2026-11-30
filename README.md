# Инструменты статического анализа MOTH

Набор скриптов, использованных при выполнении учебной работы по статическому реверсивному анализу образца MOTH. Скрипты разбирают PE, контейнер PyInstaller, байткод CPython 3.11 и вложенный JSON. Исследуемая программа не импортируется и не запускается.

## Требования

- Windows PowerShell 5.1 или PowerShell 7
- Python 3.11 или новее
- зависимости из `requirements.txt`
- `pydisasm` из пакета `xdis` для текстового листинга байткода

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:PYTHONUTF8 = '1'
```

Исследуемый EXE, извлечённые PYC и учебные документы в репозиторий не включены. Команды ниже предполагают следующую локальную структуру рядом с каталогом скриптов.

```text
project/
├── tools/                 # содержимое этого репозитория
├── 01_work/sample.bin     # рабочая копия исследуемого PE
├── 02_extracted/          # извлечённые данные
└── 03_disassembly/        # сохранённые листинги
```

## Основной порядок анализа

1. Сформировать паспорт PE и контейнера PyInstaller.

```powershell
.\tools\01_show_passport.ps1 .\01_work\sample.bin
python .\tools\pe_passport.py .\01_work\sample.bin
```

2. Статически извлечь участников PyInstaller. Второй аргумент задаёт каталог результата.

```powershell
python .\tools\extract_pyinstaller_static.py .\01_work\sample.bin .\02_extracted
```

3. При ручном извлечении добавить к marshaled code object заголовок PYC CPython 3.11.

```powershell
python .\tools\add_pyc_header.py .\02_extracted\loader_model.raw .\02_extracted\loader_model.pyc
```

4. Получить листинг нужного code object.

```powershell
pydisasm -F classic -m _f15 .\02_extracted\loader_model.pyc
```

5. Декодировать строковые пулы и восстановить результаты анализа.

```powershell
python .\tools\decode_string_pools.py .\02_extracted
python .\tools\reconstruct_findings.py .\02_extracted
.\tools\02_show_url_recovery.ps1 .\02_extracted\lab_data.pyc
```

## Назначение файлов

| Файл | Назначение |
|---|---|
| `01_show_passport.ps1` | Удобный консольный запуск паспорта PE и проверка Authenticode |
| `02_show_url_recovery.ps1` | Пошаговый вывод восстановления URL из `lab_data.pyc` |
| `show_passport_console.py` | Развёрнутый паспорт PE, секций и CArchive |
| `pe_passport.py` | Машиночитаемый паспорт PE в JSON |
| `file_passport.py` | Паспорт конкретной структуры учебного проекта |
| `extract_pyinstaller_static.py` | Статическое извлечение CArchive и выбранных участников PYZ |
| `add_pyc_header.py` | Добавление проверенного заголовка CPython 3.11 к raw code object |
| `decode_string_pool.py` | Читаемый вывод конфигурации из пула `lab_data` |
| `decode_string_pools.py` | Декодирование пулов `lab_data` и `loader_model` в JSON |
| `recover_base_url.py` | Независимая реконструкция URL из восстановленных констант |
| `show_url_recovery_console.py` | Пошаговая реконструкция URL непосредственно из PYC |
| `analyze_envelope.py` | Проверка хеша и разбор учебного JSON-конверта |
| `reconstruct_findings.py` | Сведение конфигурации, URL, подписи и результата обработки |
| `compare_attribution.py` | Сопоставление признаков с вымышленным учебным APT-атласом |
| `extracted_manifest.py` | Опись размеров и SHA-256 извлечённых объектов |
| `inspect_sources.py` | Извлечение текста и иллюстраций из материалов задания и примера отчёта |

## Ограничения

Часть небольших скриптов содержит константы, восстановленные для конкретного учебного варианта. Они предназначены для проверки и демонстрации хода анализа. Сетевые обращения, запуск образца, импорт его модулей, `exec` и `eval` не используются. Атрибуция относится только к вымышленному каталогу из учебного комплекта.
