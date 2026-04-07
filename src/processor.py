"""Core processing logic — converts a file and writes the output."""

import datetime
from pathlib import Path

from .analysis import build_analysis_section
from .converters import get_converter


class ConversionError(Exception):
    pass


def build_header(file_path: Path, label: str) -> str:
    stat = file_path.stat()
    size_kb = stat.st_size / 1024
    modified = datetime.datetime.fromtimestamp(stat.st_mtime).strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    return (
        f"# {file_path.name}\n\n"
        f"| Field | Value |\n"
        f"|---|---|\n"
        f"| **Source file** | `{file_path.name}` |\n"
        f"| **Format** | {label} |\n"
        f"| **Size** | {size_kb:.1f} KB |\n"
        f"| **Modified** | {modified} |\n"
        f"| **Converted** | {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} |\n"
    )


def process_file(
    file_path: Path,
    output_dir: Path,
    output_format: str = "md",
    overwrite: bool = False,
) -> Path:
    """Convert a single file and write output. Returns the output path."""

    entry = get_converter(file_path)
    if entry is None:
        raise ConversionError(
            f"Unsupported file type: {file_path.suffix!r}"
        )

    converter_fn, label = entry

    output_dir.mkdir(parents=True, exist_ok=True)
    stem = file_path.stem
    out_path = output_dir / f"{stem}.{output_format}"

    if out_path.exists() and not overwrite:
        # Add suffix to avoid collision
        out_path = output_dir / f"{stem}_{file_path.suffix.lstrip('.')}.{output_format}"

    try:
        body = converter_fn(file_path)
    except ImportError as e:
        raise ConversionError(f"Missing dependency: {e}") from e
    except Exception as e:
        raise ConversionError(f"Conversion failed: {e}") from e

    header = build_header(file_path, label)
    analysis = build_analysis_section(body, label)
    separator = "\n\n---\n\n"

    content_parts = [header]
    if analysis:
        content_parts.extend([analysis, body])
    else:
        content_parts.append(body)

    out_path.write_text(separator.join(content_parts), encoding="utf-8")
    return out_path
