"""Converter for presentation files (.pptx)."""

from pathlib import Path

from .common import bulletise_lines, clean_text, render_markdown_table
from ..settings import get_runtime_settings


def convert(file_path: Path) -> str:
    try:
        from pptx import Presentation
    except ImportError:
        raise ImportError("Install python-pptx: pip install python-pptx")

    prs = Presentation(file_path)
    slides: list[str] = []
    settings = get_runtime_settings()
    slide_items = list(prs.slides[: settings.max_pages]) if settings.max_pages else list(prs.slides)

    for i, slide in enumerate(slide_items, 1):
        slide_lines: list[str] = [f"## Slide {i}"]

        # Separate title from body
        title_text = ""
        body_texts: list[str] = []
        note_texts: list[str] = []
        speaker_notes = _extract_slide_notes(slide)
        if speaker_notes:
            note_texts.append(speaker_notes)

        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            if shape.shape_type == 13:  # Picture placeholder
                continue

            text = "\n".join(
                para.text.strip()
                for para in shape.text_frame.paragraphs
                if para.text.strip()
            )
            if not text:
                continue

            if shape.name.lower().startswith("title") or (
                hasattr(shape, "placeholder_format")
                and shape.placeholder_format is not None
                and shape.placeholder_format.idx == 0
            ):
                title_text = text
            else:
                body_texts.extend(
                    line for line in (clean_text(part) for part in text.splitlines()) if line
                )

        if title_text:
            slide_lines.append(f"### {clean_text(title_text)}")
        if body_texts:
            slide_lines.append("")
            slide_lines.append("### Main Points")
            slide_lines.append("")
            slide_lines.append(bulletise_lines(body_texts))

        # Extract tables from slide
        table_count = 0
        for shape in slide.shapes:
            if shape.has_table:
                table_count += 1
                table = shape.table
                rows = [
                    [clean_text(cell.text.strip()) for cell in row.cells]
                    for row in table.rows
                ]
                slide_lines.append("")
                slide_lines.append(f"### Table {table_count}")
                slide_lines.append("")
                slide_lines.append(render_markdown_table(rows))

        if note_texts:
            slide_lines.append("")
            slide_lines.append("### Speaker Notes")
            slide_lines.append("")
            slide_lines.append(bulletise_lines(note_texts))

        slides.append("\n\n".join(slide_lines))

    if settings.max_pages and len(prs.slides) > settings.max_pages:
        slides.append(
            "\n\n".join(
                [
                    "## Conversion Note",
                    "",
                    f"> Conversion limited to the first {settings.max_pages} slide(s) out of {len(prs.slides)}.",
                ]
            )
        )

    return "\n\n---\n\n".join(slides)


def _extract_slide_notes(slide) -> str:
    notes_slide = getattr(slide, "notes_slide", None)
    if notes_slide is None:
        return ""

    parts: list[str] = []
    for shape in notes_slide.shapes:
        if not getattr(shape, "has_text_frame", False):
            continue
        text = "\n".join(
            paragraph.text.strip()
            for paragraph in shape.text_frame.paragraphs
            if paragraph.text.strip()
        )
        cleaned = clean_text(text)
        if cleaned and cleaned.lower() != "click to add notes":
            parts.append(cleaned)

    return "\n".join(parts)
