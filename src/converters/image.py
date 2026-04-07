"""Converter for image files using OCR (pytesseract) or EXIF metadata."""

from pathlib import Path


def convert(file_path: Path) -> str:
    lines: list[str] = []

    # Attempt OCR
    try:
        import pytesseract
        from PIL import Image

        img = Image.open(file_path)
        ocr_text = pytesseract.image_to_string(img).strip()
        if ocr_text:
            lines.append("## Extracted Text (OCR)\n")
            lines.append(ocr_text)
    except ImportError:
        lines.append(
            "> **Note:** OCR unavailable. Install: `pip install pytesseract Pillow`"
            " and Tesseract binary (https://github.com/tesseract-ocr/tesseract)."
        )
    except Exception as e:
        lines.append(f"> OCR error: {e}")

    # Always extract EXIF/image metadata
    try:
        from PIL import Image
        from PIL.ExifTags import TAGS

        img = Image.open(file_path)
        meta_lines: list[str] = [
            f"## Image Metadata",
            f"- **Format:** {img.format}",
            f"- **Mode:** {img.mode}",
            f"- **Size:** {img.width} × {img.height} px",
        ]

        exif_data = img._getexif() if hasattr(img, "_getexif") else None
        if exif_data:
            for tag_id, value in exif_data.items():
                tag = TAGS.get(tag_id, str(tag_id))
                if isinstance(value, (str, int, float)):
                    meta_lines.append(f"- **{tag}:** {value}")

        lines.extend(meta_lines)
    except ImportError:
        pass
    except Exception:
        pass

    return "\n\n".join(lines) if lines else "(No content extracted from image)"
