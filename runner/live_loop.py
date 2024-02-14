"""Real-time runner: read frames -> lane pipeline -> PID -> annotated output."""
from __future__ import annotations

import logging
import math
import time
from dataclasses import dataclass
from typing import Iterator, Optional

import cv2
import numpy as np

from control import SteeringController
from lane_detection import LanePipeline, draw_hud, draw_lane

logger = logging.getLogger(__name__)


@dataclass
class RunStats:
    frames: int = 0
    completed: int = 0   # frames with both lanes detected
    avg_offset_px: float = 0.0


def iter_video(source: str | int) -> Iterator[np.ndarray]:
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        raise RuntimeError(f"could not open video source: {source}")
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                return
            yield frame
    finally:
        cap.release()


def run(source: str | int,
        output_path: Optional[str] = None,
        steering: Optional[SteeringController] = None,
        pipeline:  Optional[LanePipeline] = None,
        target_fps: float = 30.0) -> RunStats:
    pipeline = pipeline or LanePipeline()
    steering = steering or SteeringController()
    stats = RunStats()
    writer: Optional[cv2.VideoWriter] = None
    dt_target = 1.0 / target_fps
    sum_offset = 0.0

    for idx, frame in enumerate(iter_video(source)):
        t0 = time.perf_counter()
        result = pipeline.process(frame)
        steer_rad = steering.step(result.lateral_offset_px, dt=dt_target)
        steer_deg = math.degrees(steer_rad)

        annotated = frame.copy()
        draw_lane(annotated, result.left)
        draw_lane(annotated, result.right)
        draw_hud(
            annotated,
            frame_idx=idx,
            lateral_offset_px=result.lateral_offset_px,
            pid_output_deg=steer_deg,
            track_complete=result.track_complete,
        )

        if output_path:
            if writer is None:
                fourcc = cv2.VideoWriter_fourcc(*"mp4v")
                h, w = annotated.shape[:2]
                writer = cv2.VideoWriter(output_path, fourcc, target_fps, (w, h))
            writer.write(annotated)

        stats.frames += 1
        if result.track_complete:
            stats.completed += 1
        sum_offset += abs(result.lateral_offset_px)

        elapsed = time.perf_counter() - t0
        if elapsed < dt_target:
            time.sleep(dt_target - elapsed)

    if stats.frames:
        stats.avg_offset_px = sum_offset / stats.frames
    if writer is not None:
        writer.release()
    return stats
