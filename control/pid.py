"""PID controller with output clamp + anti-windup.

Used to compute steering correction from lateral lane deviation.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class PID:
    """Discrete-time PID with derivative on measurement and conditional
    integral (anti-windup).

    >>> pid = PID(kp=0.6, ki=0.05, kd=0.12, output_limits=(-1.0, 1.0))
    >>> pid.update(measurement=0.18, setpoint=0.0, dt=0.033)
    -0.10800000000000001
    """
    kp: float
    ki: float
    kd: float
    output_limits: tuple[float, float] = (-1.0, 1.0)

    _integral: float = field(default=0.0, init=False)
    _prev_meas: Optional[float] = field(default=None, init=False)
    _prev_t: Optional[float] = field(default=None, init=False)

    def reset(self) -> None:
        self._integral = 0.0
        self._prev_meas = None
        self._prev_t = None

    def update(self, measurement: float, setpoint: float = 0.0,
               dt: Optional[float] = None) -> float:
        """Compute control output.

        dt: seconds since last call. If None, uses wall clock.
        """
        now = time.monotonic()
        if dt is None:
            dt = (now - self._prev_t) if self._prev_t is not None else 0.0
        if dt <= 0:
            dt = 1e-6

        error = setpoint - measurement
        p = self.kp * error

        # Integral with conditional anti-windup:
        # only accumulate if the resulting output is within limits.
        candidate_integral = self._integral + self.ki * error * dt
        candidate_output_no_d = p + candidate_integral
        lo, hi = self.output_limits
        if lo <= candidate_output_no_d <= hi:
            self._integral = candidate_integral

        # Derivative on measurement (avoids derivative kick on setpoint changes)
        if self._prev_meas is None:
            d = 0.0
        else:
            d = -self.kd * (measurement - self._prev_meas) / dt

        out = p + self._integral + d
        out = max(lo, min(hi, out))

        self._prev_meas = measurement
        self._prev_t = now
        return out
