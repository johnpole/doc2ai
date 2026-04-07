"""Converter for PDF files using pdfplumber with PyMuPDF fallback."""

from pathlib import Path


def convert(file_path: Path) -> str:
    try:
        return _convert_pdfplumber(file_path)
    except ImportError:
        pass
    try:
        return _convert_pymupdf(file_path)
    except ImportError:
        raise ImportError(
            "Install a PDF library: pip install pdfplumber  OR  pip install PyMuPDF"
        )


def _convert_pdfplumber(file_path: Path) -> str:
    import pdfplumber

    sections: list[str] = []

    with pdfplumber.open(file_path) as pdf:
        for i, page in enumerate(pdf.pages, 1):
            page_lines: list[str] = [f"## Page {i}"]

            text = page.extract_text()
            if text:
                page_lines.append(text.strip())

            # Extract tables on this page
            for j, table in enumerate(page.extract_tables(), 1):
                if not table:
                    continue
                page_lines.append(f"\n### Table {j} (Page {i})")
                for k, row in enumerate(table):
                    cells = [str(c or "").strip() for c in row]
                    page_lines.append("| " + " | ".join(cells) + " |")
                    if k == 0:
                        page_lines.append(
                            "| " + " | ".join(["---"] * len(cells)) + " |"
                        )

            sections.append("\n\n".join(page_lines))

    return "\n\n---\n\n".join(sections)


def _convert_pymupdf(file_path: Path) -> str:
    import fitz  # PyMuPDF

    sections: list[str] = []
    doc = fitz.open(str(file_path))

    for i, page in enumerate(doc, 1):
        text = page.get_text().strip()
        if text:
            sections.append(f"## Page {i}\n\n{text}")

    doc.close()
    return "\n\n---\n\n".join(sections)
