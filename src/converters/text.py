"""Converter for plain text and structured text files (.txt, .md, .json, .xml, .yaml)."""

import json
from pathlib import Path


def convert(file_path: Path) -> str:
    suffix = file_path.suffix.lower()

    if suffix == ".json":
        return _convert_json(file_path)
    if suffix == ".xml":
        return _convert_xml(file_path)
    if suffix in (".yaml", ".yml"):
        return _convert_yaml(file_path)
    if suffix == ".md":
        # Already markdown — pass through as-is
        return file_path.read_text(encoding="utf-8", errors="replace")

    # Plain text
    return file_path.read_text(encoding="utf-8", errors="replace")


def _convert_json(file_path: Path) -> str:
    raw = file_path.read_text(encoding="utf-8", errors="replace")
    try:
        data = json.loads(raw)
        pretty = json.dumps(data, indent=2, ensure_ascii=False)
        return f"## JSON Content\n\n```json\n{pretty}\n```"
    except json.JSONDecodeError:
        return f"## Raw Content (invalid JSON)\n\n```\n{raw}\n```"


def _convert_xml(file_path: Path) -> str:
    try:
        import xml.dom.minidom as minidom

        raw = file_path.read_text(encoding="utf-8", errors="replace")
        dom = minidom.parseString(raw.encode("utf-8"))
        pretty = dom.toprettyxml(indent="  ")
        # Strip the XML declaration line for cleaner reading
        lines = pretty.splitlines()
        body = "\n".join(l for l in lines if l.strip() and not l.startswith("<?xml"))
        return f"## XML Content\n\n```xml\n{body}\n```"
    except Exception:
        raw = file_path.read_text(encoding="utf-8", errors="replace")
        return f"## XML Content\n\n```xml\n{raw}\n```"


def _convert_yaml(file_path: Path) -> str:
    raw = file_path.read_text(encoding="utf-8", errors="replace")
    try:
        import yaml

        data = yaml.safe_load(raw)
        formatted = yaml.dump(data, default_flow_style=False, allow_unicode=True)
        return f"## YAML Content\n\n```yaml\n{formatted}\n```"
    except ImportError:
        return f"## YAML Content\n\n```yaml\n{raw}\n```"
