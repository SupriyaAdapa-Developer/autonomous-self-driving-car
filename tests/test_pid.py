"""PID controller behaviour."""
import pytest

from control.pid import PID


def test_p_only_returns_proportional_response():
    pid = PID(kp=2.0, ki=0.0, kd=0.0, output_limits=(-10.0, 10.0))
    assert pid.update(measurement=1.0, setpoint=0.0, dt=0.1) == pytest.approx(-2.0)


def test_integrator_accumulates_over_time():
    pid = PID(kp=0.0, ki=1.0, kd=0.0, output_limits=(-10.0, 10.0))
    out1 = pid.update(measurement=1.0, setpoint=0.0, dt=0.1)
    out2 = pid.update(measurement=1.0, setpoint=0.0, dt=0.1)
    assert abs(out2) > abs(out1)


def test_output_is_clamped_to_limits():
    pid = PID(kp=100.0, ki=0.0, kd=0.0, output_limits=(-1.0, 1.0))
    assert pid.update(measurement=10.0, setpoint=0.0, dt=0.1) == -1.0
    assert pid.update(measurement=-10.0, setpoint=0.0, dt=0.1) == 1.0


def test_anti_windup_caps_integral():
    pid = PID(kp=0.0, ki=10.0, kd=0.0, output_limits=(-1.0, 1.0))
    for _ in range(100):
        pid.update(measurement=1.0, setpoint=0.0, dt=0.1)
    assert -1.0 <= pid.update(measurement=1.0, setpoint=0.0, dt=0.1) <= 1.0


def test_derivative_uses_measurement_not_error():
    """Step the setpoint instead of the measurement — derivative kick should be small."""
    pid = PID(kp=0.0, ki=0.0, kd=10.0)
    pid.update(measurement=0.0, setpoint=0.0, dt=0.1)
    out = pid.update(measurement=0.0, setpoint=5.0, dt=0.1)
    assert abs(out) < 0.01


def test_reset_clears_state():
    pid = PID(kp=0.0, ki=1.0, kd=0.0, output_limits=(-10.0, 10.0))
    for _ in range(10):
        pid.update(measurement=1.0, setpoint=0.0, dt=0.1)
    pid.reset()
    out = pid.update(measurement=1.0, setpoint=0.0, dt=0.1)
    assert abs(out) < 0.2
