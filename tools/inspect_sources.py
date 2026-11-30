from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

from docx import Document
from PIL import Image, ImageOps, ImageDraw
from pypdf import PdfReader


def extract_pdf(pdf_path: Path, output_path: Path) -> None:
    reader = PdfReader(str(pdf_path))
    chunks = []
    for number, page in enumerate(reader.pages, 1):
        chunks.append(f"\n===== PAGE {number} =====\n")
        chunks.append(page.extract_text() or "")
    output_path.write_text("".join(chunks), encoding="utf-8")


def extract_docx(docx_path: Path, output_path: Path) -> None:
    doc = Document(str(docx_path))
    lines = []
    for index, paragraph in enumerate(doc.paragraphs, 1):
        text = paragraph.text.strip()
        if text:
            lines.append(f"P{index:04d} [{paragraph.style.name}] {text}")
    for table_index, table in enumerate(doc.tables, 1):
        lines.append(f"\n===== TABLE {table_index} =====")
        for row in table.rows:
            lines.append(" | ".join(cell.text.replace("\n", " / ").strip() for cell in row.cells))
    output_path.write_text("\n".join(lines), encoding="utf-8")

    with zipfile.ZipFile(docx_path) as archive:
        media = [name for name in archive.namelist() if name.startswith("word/media/")]
    meta = {
        "paragraphs": len(doc.paragraphs),
        "tables": len(doc.tables),
        "inline_shapes": len(doc.inline_shapes),
        "sections": len(doc.sections),
        "media_files": media,
    }
    output_path.with_suffix(".json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def contact_sheet(image_paths: list[Path], output_path: Path, width: int = 440) -> None:
    thumbs = []
    for image_path in image_paths:
        with Image.open(image_path) as source:
            image = source.convert("RGB")
        height = round(image.height * width / image.width)
        image = image.resize((width, height))
        canvas = Image.new("RGB", (width + 24, height + 54), "white")
        canvas.paste(image, (12, 36))
        draw = ImageDraw.Draw(canvas)
        draw.text((12, 10), image_path.name, fill="black")
        thumbs.append(canvas)
    if not thumbs:
        return
    cols = 3
    rows = (len(thumbs) + cols - 1) // cols
    cell_w = max(img.width for img in thumbs)
    cell_h = max(img.height for img in thumbs)
    sheet = Image.new("RGB", (cols * cell_w, rows * cell_h), "#d9d9d9")
    for index, image in enumerate(thumbs):
        x = (index % cols) * cell_w
        y = (index // cols) * cell_h
        sheet.paste(ImageOps.pad(image, (cell_w, cell_h), color="white"), (x, y))
    sheet.save(output_path, quality=92)


def main() -> None:
    out_dir = Path(sys.argv[1])
    task_pdf = Path(sys.argv[2])
    apt_pdf = Path(sys.argv[3])
    sample_docx = Path(sys.argv[4])
    out_dir.mkdir(parents=True, exist_ok=True)
    extract_pdf(task_pdf, out_dir / "task.txt")
    extract_pdf(apt_pdf, out_dir / "apt.txt")
    extract_docx(sample_docx, out_dir / "sample_report.txt")
    contact_sheet(sorted(out_dir.glob("task-*.png")), out_dir / "task_contact.jpg")
    contact_sheet(sorted(out_dir.glob("apt-*.png")), out_dir / "apt_contact.jpg")


if __name__ == "__main__":
    main()
