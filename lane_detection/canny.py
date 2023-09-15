"""Canny edge detection with adaptive thresholds + ROI mask."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import cv2
import numpy as np


@dataclass
class CannyConfig:
    blur_ksize: int = 5
    low_ratio: float  = 0.66        # multiplier of median for lowThreshold
    high_ratio: float = 1.33        # multiplier of median for highThreshold
    use_clahe: bool   = False        # CLAHE preprocess for night driving


def adaptive_canny(image_bgr: np.ndarray, cfg: Optional[CannyConfig] = None) -> np.ndarray:
    """Run Canny with thresholds derived from the image's median intensity.

    Returns a uint8 single-channel edge map (255 = edge, 0 = background).
    """
    cfg = cfg or CannyConfig()
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)

    if cfg.use_clahe:
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        gray = clahe.apply(gray)

    blurred = cv2.GaussianBlur(gray, (cfg.blur_ksize, cfg.blur_ksize), 0)
    median = float(np.median(blurred))
    lo = int(max(0, cfg.low_ratio * median))
    hi = int(min(255, cfg.high_ratio * median))
    if hi <= lo:
        hi = lo + 1
    return cv2.Canny(blurred, lo, hi)


def trapezoid_roi_mask(shape: Tuple[int, int],
                       top_ratio: float = 0.62,
                       bot_ratio: float = 0.95,
                       top_w_ratio: float = 0.20,
                       bot_w_ratio: float = 0.95) -> np.ndarray:
    """Build a trapezoidal ROI mask for road-ahead.

    shape: (height, width) of the source image.
    """
    h, w = shape[:2]
    top_y = int(h * top_ratio)
    bot_y = int(h * bot_ratio)
    cx = w // 2
    pts = np.array([[
        (cx - int(w * top_w_ratio / 2), top_y),
        (cx + int(w * top_w_ratio / 2), top_y),
        (cx + int(w * bot_w_ratio / 2), bot_y),
        (cx - int(w * bot_w_ratio / 2), bot_y),
    ]], dtype=np.int32)
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.fillPoly(mask, pts, 255)
    return mask


def apply_roi(edges: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Bitwise-AND the edge map with the ROI mask."""
    return cv2.bitwise_and(edges, mask)
