"""Converter for Word documents (.docx, .odt)."""

from pathlib import Path


def convert(file_path: Path) -> str:
    suffix = file_path.suffix.lower()

    if suffix in (".docx",):
        return _convert_docx(file_path)
    if suffix in (".odt",):
        return _convert_odt(file_path)

    raise ValueError(f"Unsupported document format: {suffix}")


def _convert_docx(file_path: Path) -> str:
    try:
        from docx import Document
    except ImportError:
        raise ImportError("Install python-docx: pip install python-docx")

    doc = Document(file_path)
    lines: list[str] = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        style = para.style.name if para.style else ""
        if style.startswith("Heading 1"):
            lines.append(f"# {text}")
        elif style.startswith("Heading 2"):
            lines.append(f"## {text}")
        elif style.startswith("Heading 3"):
            lines.append(f"### {text}")
        else:
            lines.append(text)

    # Extract tables
    for i, table in enumerate(doc.tables, 1):
        lines.append(f"\n### Table {i}\n")
        for j, row in enumerate(table.rows):
            cells = [cell.text.strip() for cell in row.cells]
            lines.append("| " + " | ".join(cells) + " |")
            if j == 0:
                lines.append("| " + " | ".join(["---"] * len(cells)) + " |")

    return "\n\n".join(lines)


def _convert_odt(file_path: Path) -> str:
    try:
        from odf.opendocument import load
        from odf.text import P, H
        from odf.teletype import extractText
    except ImportError:
        raise ImportError("Install odfpy: pip install odfpy")

    doc = load(str(file_path))
    lines: list[str] = []

    for elem in doc.text.childNodes:
        text = extractText(elem).strip()
        if not text:
            continue
        tag = elem.qname[1] if hasattr(elem, "qname") else ""
        if tag == "h":
            level = elem.getAttribute("outlinelevel") or "1"
            lines.append("#" * int(level) + f" {text}")
        else:
            lines.append(text)

    return "\n\n".join(lines)
