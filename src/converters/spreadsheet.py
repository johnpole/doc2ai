"""Converter for spreadsheet files (.xlsx, .xls, .csv, .ods)."""

from pathlib import Path

from .common import render_markdown_table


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

    wb = openpyxl.load_workbook(file_path, data_only=True)
    sections: list[str] = []

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue

        # Filter out completely empty rows
        non_empty = [r for r in rows if any(c is not None for c in r)]
        if not non_empty:
            continue

        section_lines: list[str] = [f"## Sheet: {sheet_name}"]
        section_lines.append(f"- **Rows:** {len(non_empty)}")
        section_lines.append(f"- **Columns:** {max(len(row) for row in non_empty)}")
        section_lines.append("")
        section_lines.append(render_markdown_table([list(row) for row in non_empty]))

        sections.append("\n".join(section_lines))

    return "\n\n---\n\n".join(section for section in sections if section.strip())


def _convert_csv(file_path: Path) -> str:
    import csv

    with open(file_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        rows = list(reader)

    if not rows:
        return ""

    non_empty = [row for row in rows if any(cell.strip() for cell in row)]
    if not non_empty:
        return ""

    return "\n".join(
        [
            "## Sheet: CSV Data",
            f"- **Rows:** {len(non_empty)}",
            f"- **Columns:** {max(len(row) for row in non_empty)}",
            "",
            render_markdown_table(non_empty),
        ]
    )
