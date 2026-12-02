import math
import pytest

from app.control.controller import Controller

HEADING_CASES = [
    (0, 0, 0.0),
    (0, math.pi / 2, math.pi / 2),
    (math.pi / 2, 0, -math.pi / 2),
    (math.pi, -math.pi, 0.0),
    (-math.pi / 2, math.pi / 2, -math.pi),
    (3 * math.pi / 4, -3 * math.pi / 4, math.pi / 2),
]


@pytest.mark.parametrize("current_heading, target_heading, expected_error", HEADING_CASES)
def test_compute_heading_error(current_heading, target_heading, expected_error):
    controller = Controller()

    error = controller.compute_heading_error(current_heading, target_heading)
    assert error == pytest.approx(expected_error)


@pytest.mark.parametrize("bad_value", [True, False, "0.5", None])
def test_compute_heading_error_rejects_invalid_types(bad_value):
    controller = Controller()

    with pytest.raises(TypeError):
        controller.compute_heading_error(bad_value, 0.0)  # type: ignore[arg-type]

    with pytest.raises(TypeError):
        controller.compute_heading_error(0.0, bad_value)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_number", [float("inf"), float("-inf"), float("nan")])
def test_compute_heading_error_rejects_non_finite_values(bad_number):
    controller = Controller()

    with pytest.raises(ValueError):
        controller.compute_heading_error(bad_number, 0.0)

    with pytest.raises(ValueError):
        controller.compute_heading_error(0.0, bad_number)

def test_compute_steering_limits():
    controller = Controller(kp=2.0)

    # Positive error (+pi/2) with inverted sign -> -1.0
    assert controller.compute_steering(0.0, math.pi / 2) == pytest.approx(-1.0)

    # Negative error (-pi) with inverted sign -> +1.0
    assert controller.compute_steering(math.pi, 0.0) == pytest.approx(1.0)

    # Unclamped interior values
    assert controller.compute_steering(0.0, 0.1) == pytest.approx(-0.2)
    assert controller.compute_steering(0.1, 0.0) == pytest.approx(0.2)


def test_compute_steering_raw_1_5_clamped_to_1_0():
    controller = Controller(kp=0.5)

    # Error +3.0 * kp 0.5 = 1.5 magnitude -> clamped to -1.0 under inverted sign
    assert controller.compute_steering(0.0, 3.0) == pytest.approx(-1.0)

@pytest.mark.parametrize(
    "current_heading, target_heading, expected_steering",
    [
        (0.0, 0.4, -0.2),#negative steering 
        (0.0, -0.4, 0.2),#positive steering 
    ],
)
def test_compute_steering_sign_convention(
    current_heading: float, target_heading: float, expected_steering: float
):
    controller = Controller(kp=0.5)
    steering = controller.compute_steering(current_heading, target_heading)
    assert steering == pytest.approx(expected_steering)

