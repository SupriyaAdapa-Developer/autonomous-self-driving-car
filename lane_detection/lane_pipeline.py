"""End-to-end lane-detection pipeline: image -> (left lane, right lane, offset)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np

from .canny import CannyConfig, adaptive_canny, apply_roi, trapezoid_roi_mask
from .hough import HoughConfig, Lane, average_lanes, detect_segments


@dataclass
class FrameResult:
    left:  Optional[Lane]
    right: Optional[Lane]
    lateral_offset_px: float    # signed px from image centre to lane centre at y_bot
    track_complete: bool


class LanePipeline:
    """Stateful pipeline so we can keep last-good lanes across frames.

    On a frame where one lane goes missing (occlusion, dashed gap), we keep
    using the last successful lane until ``max_missing`` frames pass.
    """

    def __init__(self,
                 canny: Optional[CannyConfig] = None,
                 hough: Optional[HoughConfig] = None,
                 max_missing: int = 6) -> None:
        self.canny = canny or CannyConfig()
        self.hough = hough or HoughConfig()
        self.max_missing = max_missing
        self._last_left:  Optional[Lane] = None
        self._last_right: Optional[Lane] = None
        self._missing_left  = 0
        self._missing_right = 0

    def reset(self) -> None:
        self._last_left = self._last_right = None
        self._missing_left = self._missing_right = 0

    def process(self, image_bgr: np.ndarray) -> FrameResult:
        h, w = image_bgr.shape[:2]
        edges = adaptive_canny(image_bgr, self.canny)
        mask = trapezoid_roi_mask((h, w))
        roi = apply_roi(edges, mask)
        segments = detect_segments(roi, self.hough)
        left, right = average_lanes(segments, h, w, self.hough)

        # Carry-forward fallback per side
        if left is None and self._missing_left < self.max_missing and self._last_left:
            left = self._last_left
            self._missing_left += 1
        else:
            self._missing_left = 0 if left else self._missing_left + 1
            if left:
                self._last_left = left

        if right is None and self._missing_right < self.max_missing and self._last_right:
            right = self._last_right
            self._missing_right += 1
        else:
            self._missing_right = 0 if right else self._missing_right + 1
            if right:
                self._last_right = right

        offset, complete = self._lateral_offset(left, right, w)
        return FrameResult(left, right, offset, complete)

    @staticmethod
    def _lateral_offset(left: Optional[Lane], right: Optional[Lane],
                        image_w: int) -> Tuple[float, bool]:
        if left is None or right is None:
            return 0.0, False
        lane_centre = (left.x_bot + right.x_bot) / 2.0
        car_centre = image_w / 2.0
        return car_centre - lane_centre, True
