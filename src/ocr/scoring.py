"""Scoring helpers for picking the best OCR result."""

from __future__ import annotations

import re


def choose_best_candidate(candidates: list[dict[str, object]]) -> dict[str, object] | None:
    if not candidates:
        return None

    ranked = sorted(candidates, key=_candidate_score, reverse=True)
    return ranked[0]


def _candidate_score(candidate: dict[str, object]) -> float:
    text = str(candidate.get("text", ""))
    engine = str(candidate.get("engine", ""))
    confidence = float(candidate.get("avg_confidence", 0.0))
    word_count = int(candidate.get("word_count", 0))
    alpha_chars = len(re.findall(r"[A-Za-z0-9]", text))
    line_count = max(1, text.count("\n") + 1)
    words = re.findall(r"[A-Za-z0-9']+", text)
    avg_word_length = (
        sum(len(word) for word in words) / len(words)
        if words
        else 0.0
    )
    short_word_penalty = sum(1 for word in words if len(word) <= 2)
    garbage_penalty = len(re.findall(r"[|_=~]+", text))
    engine_bonus = 25.0 if "psm-6" in engine else 0.0
    engine_bonus -= 10.0 if "psm-11" in engine else 0.0

    return (
        alpha_chars
        + (word_count * 4.0)
        + (confidence * 2.0)
        + min(line_count, 25) * 1.5
        + (avg_word_length * 12.0)
        + engine_bonus
        - (short_word_penalty * 1.5)
        - (garbage_penalty * 6.0)
    )
