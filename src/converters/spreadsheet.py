"""Converter for spreadsheet files (.xlsx, .xls, .csv, .ods)."""

from pathlib import Path

from .common import render_markdown_table
from ..settings import get_runtime_settings


def convert(file_path: Path) -> str:
    suffix = file_path.suffix.lower()

    if suffix in (".xlsx", ".xls", ".ods"):
        return _convert_excel(file_path)
    if suffix == ".csv":
        return _convert_csv(file_path)

    raise ValueError(f"Unsupported spreadsheet format: {suffix}")


def _convert_excel(file_path: Path) -> str:
    try:
        import openpyxl
    except ImportError:
        raise ImportError("Install openpyxl: pip install openpyxl")

    wb = openpyxl.load_workbook(file_path, data_only=True, read_only=True)
    sections: list[str] = []
    settings = get_runtime_settings()

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        non_empty: list[tuple[object, ...]] = []
        truncated = False
        for row in ws.iter_rows(values_only=True):
            if not any(cell is not None for cell in row):
                continue
            non_empty.append(row)
            if settings.max_rows and len(non_empty) >= settings.max_rows:
                truncated = True
                break

        if not non_empty:
            continue

        section_lines: list[str] = [f"## Sheet: {sheet_name}"]
        section_lines.append(f"- **Rows:** {len(non_empty)}")
        section_lines.append(f"- **Columns:** {max(len(row) for row in non_empty)}")
        if truncated:
            section_lines.append(f"- **Note:** Limited to first {settings.max_rows} non-empty rows")
        section_lines.append("")
        section_lines.append(render_markdown_table([list(row) for row in non_empty]))

        sections.append("\n".join(section_lines))

    return "\n\n---\n\n".join(section for section in sections if section.strip())


def _convert_csv(file_path: Path) -> str:
    import csv

    settings = get_runtime_settings()
    with open(file_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        non_empty: list[list[str]] = []
        truncated = False
        for row in reader:
            if not any(cell.strip() for cell in row):
                continue
            non_empty.append(row)
            if settings.max_rows and len(non_empty) >= settings.max_rows:
                truncated = True
                break

    if not non_empty:
        return ""

    lines = [
        "## Sheet: CSV Data",
        f"- **Rows:** {len(non_empty)}",
        f"- **Columns:** {max(len(row) for row in non_empty)}",
    ]
    if truncated:
        lines.append(f"- **Note:** Limited to first {settings.max_rows} non-empty rows")
    lines.extend(["", render_markdown_table(non_empty)])
    return "\n".join(lines)
