"""Converter for presentation files (.pptx)."""

from pathlib import Path


def convert(file_path: Path) -> str:
    try:
        from pptx import Presentation
        from pptx.util import Pt
    except ImportError:
        raise ImportError("Install python-pptx: pip install python-pptx")

    prs = Presentation(file_path)
    slides: list[str] = []

    for i, slide in enumerate(prs.slides, 1):
        slide_lines: list[str] = [f"## Slide {i}"]

        # Separate title from body
        title_text = ""
        body_texts: list[str] = []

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
                body_texts.append(text)

        if title_text:
            slide_lines.append(f"### {title_text}")
        for body in body_texts:
            slide_lines.append(body)

        # Extract tables from slide
        for shape in slide.shapes:
            if shape.has_table:
                table = shape.table
                rows = []
                for j, row in enumerate(table.rows):
                    cells = [cell.text.strip() for cell in row.cells]
                    rows.append("| " + " | ".join(cells) + " |")
                    if j == 0:
                        rows.append("| " + " | ".join(["---"] * len(cells)) + " |")
                slide_lines.extend(rows)

        slides.append("\n\n".join(slide_lines))

    return "\n\n---\n\n".join(slides)
