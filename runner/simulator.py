"""Synthetic frame generator — useful for unit-testing the pipeline without a video file."""
from __future__ import annotations

import math
from typing import Iterator, Optional

import cv2
import numpy as np


def synthetic_road_frame(idx: int = 0, h: int = 360, w: int = 640,
                         curve: float = 0.0, lane_offset: float = 0.0) -> np.ndarray:
    """Render a flat-shaded "road" with two white lane lines plus a sky band.

    curve: pixel shift applied at top vs bottom (positive = curves right).
    lane_offset: shift the whole lane horizontally (simulates the car drifting).
    """
    img = np.full((h, w, 3), (90, 90, 90), dtype=np.uint8)  # asphalt
    cv2.rectangle(img, (0, 0), (w, int(h * 0.40)), (160, 180, 200), -1)  # sky

    cx = w // 2 + int(lane_offset)
    half = int(w * 0.30)
    top_shift = int(curve)
    pts_left = np.array([[(cx - half + top_shift, int(h * 0.62)),
                          (cx - half, int(h * 0.97))]], dtype=np.int32)
    pts_right = np.array([[(cx + half + top_shift, int(h * 0.62)),
                           (cx + half, int(h * 0.97))]], dtype=np.int32)
    cv2.polylines(img, pts_left,  isClosed=False, color=(240, 240, 240), thickness=6)
    cv2.polylines(img, pts_right, isClosed=False, color=(240, 240, 240), thickness=6)
    cv2.putText(img, f"sim idx={idx}", (10, 24),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (50, 50, 50), 1, cv2.LINE_AA)
    return img


def simulated_track(num_frames: int = 240, *, drift_amp: float = 30.0) -> Iterator[np.ndarray]:
    """Yield a curved-track sequence: lane drifts, then recovers."""
    for i in range(num_frames):
        phase = i / num_frames
        curve = math.sin(phase * 2 * math.pi) * 80.0
        lane_offset = math.sin(phase * 4 * math.pi) * drift_amp
        yield synthetic_road_frame(i, curve=curve, lane_offset=lane_offset)
