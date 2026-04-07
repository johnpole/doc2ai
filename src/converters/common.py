"""Shared formatting helpers for converter output."""

from __future__ import annotations

import re


def clean_text(text: str) -> str:
    """Collapse noisy whitespace while preserving paragraph breaks."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def clean_cell(value) -> str:
    text = "" if value is None else str(value)
    text = clean_text(text).replace("\n", "<br>")
    return text.replace("|", "\\|")


def render_markdown_table(rows: list[list[object]]) -> str:
    """Render a safe Markdown table from row data."""
    if not rows:
        return ""

    normalised = [list(row) for row in rows if any(cell not in (None, "") for cell in row)]
    if not normalised:
        return ""

    width = max(len(row) for row in normalised)
    padded = [row + [""] * (width - len(row)) for row in normalised]
    header = [clean_cell(cell) for cell in padded[0]]
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join(["---"] * width) + " |",
    ]

    for row in padded[1:]:
        lines.append("| " + " | ".join(clean_cell(cell) for cell in row) + " |")

    return "\n".join(lines)


def bulletise_lines(lines: list[str]) -> str:
    items = [clean_text(line) for line in lines if clean_text(line)]
    return "\n".join(f"- {item}" for item in items)
