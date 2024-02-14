"""Convert lane lateral deviation -> steering angle (radians).

Lateral deviation is in pixels (positive = car drifted right of lane center).
Output is bounded to [-max_steer_rad, +max_steer_rad].
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .pid import PID


@dataclass
class SteeringController:
    """Lateral-deviation PID with a small kinematic feed-forward.

    pixel_to_meters: how many metres per pixel at the projection plane.
    wheelbase_m:     vehicle wheelbase used for the feed-forward term.
    max_steer_rad:   physical steering limit (default ~25°).
    """
    pixel_to_meters: float = 0.0035
    wheelbase_m: float     = 0.32
    max_steer_rad: float   = math.radians(25.0)

    kp: float = 0.6
    ki: float = 0.05
    kd: float = 0.12

    def __post_init__(self) -> None:
        self._pid = PID(
            kp=self.kp, ki=self.ki, kd=self.kd,
            output_limits=(-self.max_steer_rad, self.max_steer_rad),
        )

    def reset(self) -> None:
        self._pid.reset()

    def step(self, lateral_offset_px: float, curvature_1pm: float = 0.0,
             dt: float = 0.033) -> float:
        """Compute steering angle for this frame.

        lateral_offset_px: horizontal pixel offset of car centre from lane centre
                           (positive = right of centre).
        curvature_1pm:     lane curvature in 1/metres (signed).
        """
        offset_m = lateral_offset_px * self.pixel_to_meters
        feed_forward = math.atan(self.wheelbase_m * curvature_1pm)
        feedback = self._pid.update(measurement=offset_m, setpoint=0.0, dt=dt)
        steer = feed_forward + feedback
        return max(-self.max_steer_rad, min(self.max_steer_rad, steer))
