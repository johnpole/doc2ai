"""Structured local OCR pipeline."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .preprocess import build_ocr_variants
from .regions import detect_candidate_regions
from .scoring import choose_best_candidate
from .tesseract import extract_candidates

if TYPE_CHECKING:
    from PIL.Image import Image


def extract_text_from_image(image: "Image") -> dict[str, object] | None:
    """Run local OCR across multiple preprocessed variants and choose the best text."""
    regions = detect_candidate_regions(image)
    all_candidates: list[dict[str, object]] = []

    for region_name, region_image in regions:
        region_candidates: list[dict[str, object]] = []
        for variant_name, variant_image in build_ocr_variants(region_image):
            try:
                variant_candidates = extract_candidates(variant_image)
            except ImportError:
                raise

            for candidate in variant_candidates:
                enriched = dict(candidate)
                enriched["region"] = region_name
                enriched["variant"] = variant_name
                region_candidates.append(enriched)
                all_candidates.append(enriched)

        best_region_candidate = choose_best_candidate(region_candidates)
        if best_region_candidate is None:
            continue

        if region_name.startswith("detected-screen-left"):
            preferred = _prefer_structured_screen_candidate(
                region_candidates,
                best_region_candidate,
            )
            if (
                float(preferred.get("avg_confidence", 0.0)) >= 70.0
                and int(preferred.get("word_count", 0)) >= 50
            ):
                return preferred

        if region_name == "detected-screen":
            return _prefer_structured_screen_candidate(
                region_candidates,
                best_region_candidate,
            )

    return choose_best_candidate(all_candidates)


def _prefer_structured_screen_candidate(
    region_candidates: list[dict[str, object]],
    fallback: dict[str, object],
) -> dict[str, object]:
    psm6_candidates = [
        candidate
        for candidate in region_candidates
        if "psm-6" in str(candidate.get("engine", ""))
    ]
    if not psm6_candidates:
        return fallback

    best_psm6 = choose_best_candidate(psm6_candidates)
    if best_psm6 is None:
        return fallback

    if float(best_psm6.get("avg_confidence", 0.0)) >= 55.0:
        return best_psm6

    return fallback
