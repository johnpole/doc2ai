"""Converter for image files using a structured local OCR pipeline."""

from __future__ import annotations

from pathlib import Path

from ..ocr import extract_text_from_image


def convert(file_path: Path) -> str:
    try:
        from PIL import Image
    except ImportError as exc:
        raise ImportError("Install Pillow: pip install Pillow") from exc

    image = Image.open(file_path)
    lines = [_build_metadata_section(image)]

    ocr_result = extract_text_from_image(image)
    if ocr_result:
        lines.append(_build_ocr_section(ocr_result))
    else:
        lines.append(_build_ocr_help_section())

    return "\n\n".join(lines)


def _build_metadata_section(image) -> str:
    meta_lines = [
        "## Image Metadata",
        f"- **Format:** {image.format}",
        f"- **Mode:** {image.mode}",
        f"- **Size:** {image.width} x {image.height} px",
    ]
    meta_lines.extend(_extract_exif(image))
    return "\n".join(meta_lines)


def _build_ocr_section(result: dict[str, object]) -> str:
    engine = result.get("engine", "Tesseract")
    region = result.get("region", "full-image")
    variant = result.get("variant", "base")
    confidence = float(result.get("avg_confidence", 0.0))
    text = str(result.get("text", "")).strip()

    return (
        "## Extracted Text (OCR)\n\n"
        f"> Engine: {engine}\n"
        f"> Region: {region}\n"
        f"> Preprocessing: {variant}\n"
        f"> Average confidence: {confidence:.1f}\n\n"
        f"{text}"
    )


def _build_ocr_help_section() -> str:
    return (
        "## Extracted Text (OCR)\n\n"
        "> No text was detected.\n"
        "> Install `opencv-python`, `pytesseract`, and the system `tesseract` binary "
        "for the strongest local non-AI OCR pipeline."
    )


def _extract_exif(image) -> list[str]:
    try:
        from PIL.ExifTags import TAGS
    except ImportError:
        return []

    exif_data = image.getexif() if hasattr(image, "getexif") else None
    if not exif_data:
        return []

    lines: list[str] = []
    for tag_id, value in exif_data.items():
        if not isinstance(value, (str, int, float)):
            continue
        tag = TAGS.get(tag_id, str(tag_id))
        lines.append(f"- **{tag}:** {value}")
    return lines
