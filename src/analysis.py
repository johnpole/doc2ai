"""Local, lightweight post-processing helpers for AI-ready summaries."""

from __future__ import annotations

import math
import re
from collections import Counter


_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "for",
    "from", "had", "has", "have", "he", "her", "his", "if", "in", "into",
    "is", "it", "its", "itself", "more", "most", "of", "on", "or", "our",
    "out", "she", "so", "than", "that", "the", "their", "them", "there",
    "these", "they", "this", "those", "to", "too", "up", "us", "was", "we",
    "were", "what", "when", "where", "which", "who", "will", "with", "you",
    "your",
}


def build_analysis_section(body: str, label: str) -> str:
    """Generate a compact local summary and keyword section."""
    text = _normalise_markdown_for_analysis(body)
    if not text:
        return ""

    sections: list[str] = ["## AI-Ready Analysis"]
    sections.append(f"- **Detected format:** {label}")
    sections.append(f"- **Estimated words:** {len(text.split())}")

    keywords = _extract_keywords(text)
    if keywords:
        sections.append(
            "- **Key topics:** " + ", ".join(f"`{keyword}`" for keyword in keywords)
        )

    summary = _summarise_text(text)
    if summary:
        sections.append("\n### Summary\n")
        sections.extend(f"- {sentence}" for sentence in summary)

    return "\n".join(sections)


def _normalise_markdown_for_analysis(body: str) -> str:
    text = body
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", text)
    text = re.sub(r"\[[^\]]+\]\([^)]+\)", " ", text)
    text = re.sub(r"^\s{0,3}#+\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s{0,3}[-*]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\|.*\|$", " ", text, flags=re.MULTILINE)
    text = re.sub(r"`+", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _extract_keywords(text: str, limit: int = 8) -> list[str]:
    words = re.findall(r"[A-Za-z][A-Za-z0-9_-]{2,}", text.lower())
    counts = Counter(word for word in words if word not in _STOPWORDS)
    return [word for word, _ in counts.most_common(limit)]


def _summarise_text(text: str, max_sentences: int = 5) -> list[str]:
    sentences = _split_sentences(text)
    if len(sentences) <= max_sentences:
        return sentences

    words = re.findall(r"[A-Za-z][A-Za-z0-9_-]{2,}", text.lower())
    freq = Counter(word for word in words if word not in _STOPWORDS)
    if not freq:
        return sentences[:max_sentences]

    max_freq = max(freq.values())
    weighted = {word: count / max_freq for word, count in freq.items()}

    ranked: list[tuple[float, int, str]] = []
    for idx, sentence in enumerate(sentences):
        sentence_words = re.findall(r"[A-Za-z][A-Za-z0-9_-]{2,}", sentence.lower())
        if not sentence_words:
            continue
        score = sum(weighted.get(word, 0.0) for word in sentence_words)
        length_penalty = math.sqrt(max(len(sentence_words), 1))
        ranked.append((score / length_penalty, idx, sentence.strip()))

    ranked.sort(key=lambda item: item[0], reverse=True)
    top = sorted(ranked[:max_sentences], key=lambda item: item[1])
    return [sentence for _, _, sentence in top]


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text)
    sentences = [part.strip() for part in parts if len(part.strip()) >= 25]
    return sentences[:20] if len(sentences) > 20 else sentences
