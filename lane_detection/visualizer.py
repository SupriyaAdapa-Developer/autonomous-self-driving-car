"""Drawing helpers — overlay lanes, PID HUD, status text."""
from __future__ import annotations

from typing import Optional

import cv2
import numpy as np

from .hough import Lane


GREEN = (0, 255, 0)
ORANGE = (0, 165, 255)
WHITE = (240, 240, 240)


def draw_lane(image: np.ndarray, lane: Optional[Lane], color=GREEN, thickness: int = 6) -> None:
    if lane is None:
        return
    cv2.line(image, (lane.x_top, lane.y_top), (lane.x_bot, lane.y_bot), color, thickness)


def draw_hud(image: np.ndarray, *, frame_idx: int, lateral_offset_px: float,
             pid_output_deg: float, track_complete: bool) -> None:
    h, w = image.shape[:2]
    pad = 12
    cv2.rectangle(image, (pad, pad), (pad + 220, pad + 90), (20, 20, 20), -1)
    cv2.putText(image, f"FRAME {frame_idx:03d}", (pad + 8, pad + 24),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, WHITE, 1, cv2.LINE_AA)
    cv2.putText(image, f"PID  {pid_output_deg:+.2f} deg", (pad + 8, pad + 48),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, ORANGE, 1, cv2.LINE_AA)
    cv2.putText(image, f"offset {lateral_offset_px:+.1f} px",
                (pad + 8, pad + 72),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, WHITE, 1, cv2.LINE_AA)
    if track_complete:
        cv2.putText(image, "track ok", (pad + 8, pad + 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, GREEN, 1, cv2.LINE_AA)
