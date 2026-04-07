"""Converter for PDF files using pdfplumber with PyMuPDF fallback."""

from pathlib import Path

from .common import clean_text, render_markdown_table
from ..settings import get_runtime_settings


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
    settings = get_runtime_settings()

    with pdfplumber.open(file_path) as pdf:
        total_pages = len(pdf.pages)
        pages = pdf.pages[: settings.max_pages] if settings.max_pages else pdf.pages
        for i, page in enumerate(pages, 1):
            page_lines: list[str] = [f"## Page {i}"]

            text = page.extract_text(x_tolerance=2, y_tolerance=3)
            if text:
                cleaned_text = clean_text(text)
                if cleaned_text:
                    page_lines.append("")
                    page_lines.append(cleaned_text)

            # Extract tables on this page
            table_count = 0
            for j, table in enumerate(page.extract_tables(), 1):
                if not table:
                    continue
                rendered = render_markdown_table([list(row) for row in table])
                if not rendered:
                    continue
                table_count += 1
                page_lines.append("")
                page_lines.append(f"### Table {table_count} (Page {i})")
                page_lines.append("")
                page_lines.append(rendered)

            if len(page_lines) == 1:
                page_lines.append("")
                page_lines.append("> No readable text extracted from this page.")

            sections.append("\n\n".join(page_lines))

        if settings.max_pages and total_pages > settings.max_pages:
            sections.append(
                "\n\n".join(
                    [
                        "## Conversion Note",
                        "",
                        f"> Conversion limited to the first {settings.max_pages} page(s) out of {total_pages}.",
                    ]
                )
            )

    return "\n\n---\n\n".join(sections)


def _convert_pymupdf(file_path: Path) -> str:
    import fitz  # PyMuPDF

    sections: list[str] = []
    doc = fitz.open(str(file_path))
    settings = get_runtime_settings()
    total_pages = len(doc)
    pages = list(doc[: settings.max_pages]) if settings.max_pages else list(doc)

    for i, page in enumerate(pages, 1):
        text = clean_text(page.get_text("text"))
        if text:
            sections.append(f"## Page {i}\n\n{text}")
        else:
            sections.append(f"## Page {i}\n\n> No readable text extracted from this page.")

    if settings.max_pages and total_pages > settings.max_pages:
        sections.append(
            "\n\n".join(
                [
                    "## Conversion Note",
                    "",
                    f"> Conversion limited to the first {settings.max_pages} page(s) out of {total_pages}.",
                ]
            )
        )

    doc.close()
    return "\n\n---\n\n".join(sections)
