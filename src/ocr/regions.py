"""Region detection helpers for OCR on photos of slides and screens."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PIL.Image import Image


def detect_candidate_regions(image: "Image") -> list[tuple[str, "Image"]]:
    """Return OCR-friendly crops such as a likely presentation screen region."""
    full_region = ("full-image", image)

    try:
        import cv2
        import numpy as np
        from PIL import Image as PILImage
    except ImportError:
        return [full_region]

    rgb = image.convert("RGB")
    array = np.array(rgb)
    height, width = array.shape[:2]
    search_height = max(1, int(height * 0.72))
    top_region = array[:search_height, :]

    gray = cv2.cvtColor(top_region, cv2.COLOR_RGB2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    thresh = cv2.threshold(blur, 185, 255, cv2.THRESH_BINARY)[1]

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 25))
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    best_box = None
    best_area = 0

    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        area = w * h
        if area < width * height * 0.08:
            continue
        aspect_ratio = w / max(h, 1)
        if aspect_ratio < 1.1:
            continue
        if y > search_height * 0.3:
            continue
        if area > best_area:
            best_box = (x, y, w, h)
            best_area = area

    if best_box is None:
        return [full_region]

    x, y, w, h = best_box
    pad_x = int(w * 0.04)
    pad_y = int(h * 0.06)
    left = max(0, x - pad_x)
    top = max(0, y - pad_y)
    right = min(width, x + w + pad_x)
    bottom = min(height, y + h + pad_y)

    crop = rgb.crop((left, top, right, bottom))
    screen_region = PILImage.fromarray(np.array(crop))
    focused_regions = _build_screen_subregions(screen_region)
    return [*focused_regions, ("detected-screen", screen_region), full_region]


def _build_screen_subregions(screen_image: "Image") -> list[tuple[str, "Image"]]:
    width, height = screen_image.size
    left_focus = screen_image.crop((0, 0, int(width * 0.68), height))
    upper_left_focus = screen_image.crop((0, 0, int(width * 0.72), int(height * 0.78)))
    return [
        ("detected-screen-left", left_focus),
        ("detected-screen-left-top", upper_left_focus),
    ]
