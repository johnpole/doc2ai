"""Converter for EPUB e-book files."""

from pathlib import Path


def convert(file_path: Path) -> str:
    try:
        import ebooklib
        from ebooklib import epub
        from bs4 import BeautifulSoup
    except ImportError:
        raise ImportError(
            "Install: pip install ebooklib beautifulsoup4 lxml"
        )

    book = epub.read_epub(str(file_path))
    chapters: list[str] = []

    for item in book.get_items_of_type(ebooklib.ITEM_DOCUMENT):
        soup = BeautifulSoup(item.get_content(), "lxml")
        for tag in soup(["script", "style"]):
            tag.decompose()
        text = soup.get_text("\n", strip=True)
        if text.strip():
            chapters.append(text.strip())

    return "\n\n---\n\n".join(chapters)
