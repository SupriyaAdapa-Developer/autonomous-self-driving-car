"""SteeringController integration."""
import math

from control.steering import SteeringController


def test_zero_offset_produces_zero_steer():
    s = SteeringController()
    out = s.step(lateral_offset_px=0.0, dt=0.033)
    assert abs(out) < 1e-6


def test_positive_offset_produces_negative_steer():
    """Drift right of centre => steer left (negative)."""
    s = SteeringController()
    out = s.step(lateral_offset_px=20.0, dt=0.033)
    assert out < 0


def test_negative_offset_produces_positive_steer():
    s = SteeringController()
    out = s.step(lateral_offset_px=-20.0, dt=0.033)
    assert out > 0


def test_steer_is_bounded_by_max_angle():
    s = SteeringController(max_steer_rad=math.radians(25.0))
    out = s.step(lateral_offset_px=10000.0, dt=0.033)
    assert abs(out) <= math.radians(25.0) + 1e-9


def test_curvature_feed_forward_changes_output():
    s = SteeringController()
    s.reset()
    a = s.step(lateral_offset_px=0.0, curvature_1pm=0.0, dt=0.033)
    s.reset()
    b = s.step(lateral_offset_px=0.0, curvature_1pm=0.05, dt=0.033)
    assert b != a
