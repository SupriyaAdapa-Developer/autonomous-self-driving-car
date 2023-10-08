"""Hough Line Transform → left/right lane line averaging."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

import cv2
import numpy as np


@dataclass
class HoughConfig:
    rho: int               = 1
    theta_deg: float       = 1.0
    threshold: int         = 50
    min_line_len: int      = 40
    max_line_gap: int      = 80
    min_slope_abs: float   = 0.45    # discard near-horizontal noise
    max_slope_abs: float   = 4.0     # discard near-vertical wall edges


@dataclass
class Lane:
    """Two endpoints describing a fitted lane line, from y=top to y=bottom."""
    x_top: int
    y_top: int
    x_bot: int
    y_bot: int
    slope: float
    intercept: float

    def as_tuple(self) -> Tuple[int, int, int, int]:
        return self.x_top, self.y_top, self.x_bot, self.y_bot


def detect_segments(edge_roi: np.ndarray, cfg: Optional[HoughConfig] = None) -> np.ndarray:
    cfg = cfg or HoughConfig()
    lines = cv2.HoughLinesP(
        edge_roi,
        rho=cfg.rho,
        theta=np.deg2rad(cfg.theta_deg),
        threshold=cfg.threshold,
        minLineLength=cfg.min_line_len,
        maxLineGap=cfg.max_line_gap,
    )
    return np.zeros((0, 4), dtype=np.int32) if lines is None else lines.reshape(-1, 4)


def _split_left_right(segments: np.ndarray, image_w: int,
                      cfg: HoughConfig) -> Tuple[List[Tuple[float, float]], List[Tuple[float, float]]]:
    """Split segments into (left lines slope/intercept) and (right lines slope/intercept)."""
    lefts: List[Tuple[float, float]] = []
    rights: List[Tuple[float, float]] = []
    cx = image_w / 2.0

    for x1, y1, x2, y2 in segments:
        if x2 == x1:
            continue
        slope = (y2 - y1) / (x2 - x1)
        if abs(slope) < cfg.min_slope_abs or abs(slope) > cfg.max_slope_abs:
            continue
        intercept = y1 - slope * x1
        # Negative slope = left lane (y goes up as x decreases in image coords)
        if slope < 0 and (x1 + x2) / 2 < cx:
            lefts.append((slope, intercept))
        elif slope > 0 and (x1 + x2) / 2 > cx:
            rights.append((slope, intercept))
    return lefts, rights


def _avg_lane(side: List[Tuple[float, float]], y_top: int, y_bot: int) -> Optional[Lane]:
    if not side:
        return None
    s, i = np.average(side, axis=0)
    if abs(s) < 1e-3:
        return None
    x_top = int((y_top - i) / s)
    x_bot = int((y_bot - i) / s)
    return Lane(x_top, y_top, x_bot, y_bot, float(s), float(i))


def average_lanes(segments: np.ndarray, image_h: int, image_w: int,
                  cfg: Optional[HoughConfig] = None,
                  y_top_ratio: float = 0.62,
                  y_bot_ratio: float = 0.97
                  ) -> Tuple[Optional[Lane], Optional[Lane]]:
    cfg = cfg or HoughConfig()
    lefts, rights = _split_left_right(segments, image_w, cfg)
    y_top = int(image_h * y_top_ratio)
    y_bot = int(image_h * y_bot_ratio)
    return _avg_lane(lefts, y_top, y_bot), _avg_lane(rights, y_top, y_bot)
