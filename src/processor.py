"""Core processing logic — converts a file and writes the output."""

import datetime
import re
from pathlib import Path

from .analysis import build_analysis_section
from .converters import get_converter
from .settings import get_runtime_settings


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
    content = build_output_content(file_path, output_format=output_format)
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = file_path.stem
    out_path = output_dir / f"{stem}.{output_format}"

    if out_path.exists() and not overwrite:
        # Add suffix to avoid collision
        out_path = output_dir / f"{stem}_{file_path.suffix.lstrip('.')}.{output_format}"

    out_path.write_text(content, encoding="utf-8")
    return out_path


def build_output_content(file_path: Path, output_format: str = "md") -> str:
    """Convert a file and return rendered output content."""

    entry = get_converter(file_path)
    if entry is None:
        raise ConversionError(
            f"Unsupported file type: {file_path.suffix!r}"
        )

    converter_fn, label = entry

    try:
        body = converter_fn(file_path)
    except ImportError as e:
        raise ConversionError(f"Missing dependency: {e}") from e
    except Exception as e:
        raise ConversionError(f"Conversion failed: {e}") from e

    settings = get_runtime_settings()
    header = build_header(file_path, label)
    analysis = build_analysis_section(body, label) if settings.include_analysis else ""
    separator = "\n\n---\n\n"

    content_parts = [header]
    if analysis:
        content_parts.extend([analysis, body])
    else:
        content_parts.append(body)

    markdown_content = separator.join(content_parts)
    if output_format == "txt":
        return markdown_to_text(markdown_content)
    return markdown_content


def markdown_to_text(markdown: str) -> str:
    """Render markdown-ish conversion output into lean plain text."""
    text = markdown
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\|[-| ]+\|?$", "", text, flags=re.MULTILINE)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"^\|\s*(.*?)\s*\|$", lambda m: m.group(1).replace(" | ", "    "), text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[-*]\s+", "- ", text, flags=re.MULTILINE)
    text = text.replace("<br>", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"
