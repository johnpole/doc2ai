"""Converter for HTML/web files."""

from pathlib import Path


def convert(file_path: Path) -> str:
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        raise ImportError("Install beautifulsoup4: pip install beautifulsoup4 lxml")

    content = file_path.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(content, "lxml")

    # Remove script/style noise
    for tag in soup(["script", "style", "noscript", "meta", "link"]):
        tag.decompose()

    lines: list[str] = []

    for elem in soup.find_all(
        ["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "table", "pre", "code"]
    ):
        tag = elem.name
        text = elem.get_text(" ", strip=True)
        if not text:
            continue

        if tag == "h1":
            lines.append(f"# {text}")
        elif tag == "h2":
            lines.append(f"## {text}")
        elif tag == "h3":
            lines.append(f"### {text}")
        elif tag in ("h4", "h5", "h6"):
            lines.append(f"#### {text}")
        elif tag == "li":
            lines.append(f"- {text}")
        elif tag in ("pre", "code"):
            lines.append(f"```\n{text}\n```")
        elif tag == "table":
            lines.extend(_table_to_md(elem))
        else:
            lines.append(text)

    return "\n\n".join(lines)


def _table_to_md(table_elem) -> list[str]:
    rows = table_elem.find_all("tr")
    if not rows:
        return []
    result: list[str] = []
    for i, row in enumerate(rows):
        cells = [td.get_text(" ", strip=True) for td in row.find_all(["th", "td"])]
        result.append("| " + " | ".join(cells) + " |")
        if i == 0:
            result.append("| " + " | ".join(["---"] * len(cells)) + " |")
    return result
