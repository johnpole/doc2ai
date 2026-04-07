"""Maps file extensions to converter modules."""

from pathlib import Path
from typing import Callable

from . import document, spreadsheet, presentation, pdf, web, image, audio, video, text, epub

# (extension -> converter function, human label)
_REGISTRY: dict[str, tuple[Callable[[Path], str], str]] = {
    # Documents
    ".docx": (document.convert, "Word Document"),
    ".odt":  (document.convert, "OpenDocument Text"),
    # Spreadsheets
    ".xlsx": (spreadsheet.convert, "Excel Spreadsheet"),
    ".xls":  (spreadsheet.convert, "Excel Spreadsheet (Legacy)"),
    ".ods":  (spreadsheet.convert, "OpenDocument Spreadsheet"),
    ".csv":  (spreadsheet.convert, "CSV"),
    # Presentations
    ".pptx": (presentation.convert, "PowerPoint Presentation"),
    # PDF
    ".pdf":  (pdf.convert, "PDF"),
    # Web
    ".html": (web.convert, "HTML"),
    ".htm":  (web.convert, "HTML"),
    # Images
    ".jpg":  (image.convert, "JPEG Image"),
    ".jpeg": (image.convert, "JPEG Image"),
    ".png":  (image.convert, "PNG Image"),
    ".gif":  (image.convert, "GIF Image"),
    ".bmp":  (image.convert, "BMP Image"),
    ".tiff": (image.convert, "TIFF Image"),
    ".tif":  (image.convert, "TIFF Image"),
    ".webp": (image.convert, "WebP Image"),
    # Audio
    ".mp3":  (audio.convert, "MP3 Audio"),
    ".wav":  (audio.convert, "WAV Audio"),
    ".m4a":  (audio.convert, "M4A Audio"),
    ".flac": (audio.convert, "FLAC Audio"),
    ".ogg":  (audio.convert, "OGG Audio"),
    # Video
    ".mp4":  (video.convert, "MP4 Video"),
    ".mov":  (video.convert, "MOV Video"),
    ".avi":  (video.convert, "AVI Video"),
    ".mkv":  (video.convert, "MKV Video"),
    ".webm": (video.convert, "WebM Video"),
    # Text / structured
    ".txt":  (text.convert, "Plain Text"),
    ".md":   (text.convert, "Markdown"),
    ".json": (text.convert, "JSON"),
    ".xml":  (text.convert, "XML"),
    ".yaml": (text.convert, "YAML"),
    ".yml":  (text.convert, "YAML"),
    # E-books
    ".epub": (epub.convert, "EPUB"),
}

SUPPORTED_EXTENSIONS = sorted(_REGISTRY.keys())


def get_converter(file_path: Path) -> tuple[Callable[[Path], str], str] | None:
    """Return (converter_fn, label) for the file, or None if unsupported."""
    return _REGISTRY.get(file_path.suffix.lower())
