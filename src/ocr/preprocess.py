"""Image preprocessing utilities for stronger local OCR."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PIL.Image import Image


def build_ocr_variants(image: "Image") -> list[tuple[str, "Image"]]:
    """Return multiple preprocessed image variants for OCR retries."""
    base = _prepare_base_image(image)
    variants: list[tuple[str, Image]] = [("enhanced-gray", base)]

    try:
        import cv2
        import numpy as np
        from PIL import Image as PILImage
    except ImportError:
        variants.append(("fallback-threshold", _simple_threshold(base)))
        return variants

    array = np.array(base)
    if len(array.shape) == 3:
        gray = cv2.cvtColor(array, cv2.COLOR_RGB2GRAY)
    else:
        gray = array

    gray = _resize_for_ocr(gray, cv2)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    gray = _deskew(gray, cv2)

    adaptive = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11,
    )
    otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    adaptive = cv2.morphologyEx(adaptive, cv2.MORPH_CLOSE, kernel)
    otsu = cv2.morphologyEx(otsu, cv2.MORPH_CLOSE, kernel)

    variants.extend(
        [
            ("opencv-adaptive-threshold", PILImage.fromarray(adaptive)),
            ("opencv-otsu-threshold", PILImage.fromarray(otsu)),
        ]
    )
    return variants


def _prepare_base_image(image: "Image") -> "Image":
    from PIL import ImageOps

    prepared = ImageOps.exif_transpose(image)
    prepared = ImageOps.autocontrast(prepared)
    if prepared.mode != "L":
        prepared = prepared.convert("L")

    width, height = prepared.size
    if max(width, height) < 1600:
        scale = 2
        prepared = prepared.resize((width * scale, height * scale))
    return prepared


def _simple_threshold(image: "Image") -> "Image":
    return image.point(lambda px: 255 if px > 160 else 0)


def _resize_for_ocr(gray, cv2):
    height, width = gray.shape[:2]
    if max(height, width) >= 1800:
        return gray

    scale = max(1.0, 1800 / max(height, width))
    return cv2.resize(
        gray,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_CUBIC,
    )


def _deskew(gray, cv2):
    coords = cv2.findNonZero(255 - gray)
    if coords is None:
        return gray

    angle = cv2.minAreaRect(coords)[-1]
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle

    if abs(angle) < 0.5:
        return gray

    height, width = gray.shape[:2]
    center = (width // 2, height // 2)
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    return cv2.warpAffine(
        gray,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
