"""Converter for spreadsheet files (.xlsx, .xls, .csv, .ods)."""

from pathlib import Path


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

        section_lines: list[str] = [f"## Sheet: {sheet_name}\n"]

        # Filter out completely empty rows
        non_empty = [r for r in rows if any(c is not None for c in r)]
        if not non_empty:
            continue

        header = [str(c) if c is not None else "" for c in non_empty[0]]
        section_lines.append("| " + " | ".join(header) + " |")
        section_lines.append("| " + " | ".join(["---"] * len(header)) + " |")

        for row in non_empty[1:]:
            cells = [str(c) if c is not None else "" for c in row]
            # Pad to header length
            while len(cells) < len(header):
                cells.append("")
            section_lines.append("| " + " | ".join(cells) + " |")

        sections.append("\n".join(section_lines))

    return "\n\n".join(sections)


def _convert_csv(file_path: Path) -> str:
    import csv

    lines: list[str] = []
    with open(file_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        rows = list(reader)

    if not rows:
        return ""

    lines.append("| " + " | ".join(rows[0]) + " |")
    lines.append("| " + " | ".join(["---"] * len(rows[0])) + " |")

    for row in rows[1:]:
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)
