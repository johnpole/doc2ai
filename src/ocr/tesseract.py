"""Tesseract OCR helpers with multiple page segmentation retries."""

from __future__ import annotations

from statistics import mean
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PIL.Image import Image


_TESSERACT_CONFIGS = (
    ("psm-6", "--oem 3 --psm 6"),
    ("psm-11", "--oem 3 --psm 11"),
)


def extract_candidates(image: "Image") -> list[dict[str, object]]:
    try:
        import pytesseract
        from pytesseract import Output
    except ImportError as exc:
        raise ImportError(
            "Install pytesseract and the Tesseract binary for local OCR."
        ) from exc

    candidates: list[dict[str, object]] = []
    for config_name, config in _TESSERACT_CONFIGS:
        data = pytesseract.image_to_data(
            image,
            config=config,
            output_type=Output.DICT,
            timeout=12,
        )
        words = [word.strip() for word in data.get("text", []) if word.strip()]
        confidences = [
            float(conf)
            for conf in data.get("conf", [])
            if str(conf).strip() not in {"", "-1"}
        ]
        text = _join_words_as_lines(data)
        if not text.strip():
            continue
        candidates.append(
            {
                "engine": f"Tesseract ({config_name})",
                "text": text.strip(),
                "word_count": len(words),
                "avg_confidence": mean(confidences) if confidences else 0.0,
            }
        )

    return candidates


def _join_words_as_lines(data: dict[str, list[object]]) -> str:
    lines: dict[tuple[int, int, int], list[str]] = {}
    total = len(data.get("text", []))
    for idx in range(total):
        text = str(data["text"][idx]).strip()
        if not text:
            continue
        key = (
            int(data["block_num"][idx]),
            int(data["par_num"][idx]),
            int(data["line_num"][idx]),
        )
        lines.setdefault(key, []).append(text)

    ordered = [" ".join(words).strip() for _, words in sorted(lines.items())]
    return "\n".join(line for line in ordered if line)
