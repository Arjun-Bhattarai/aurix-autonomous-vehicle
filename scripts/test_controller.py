import math
import pytest

from app.control.controller import Controller


def test_compute_heading_error():
    controller = Controller()

    test_cases = [
        (0, 0, 0.0),
        (0, math.pi / 2, math.pi / 2),
        (math.pi / 2, 0, -math.pi / 2),
        (math.pi, -math.pi, 0.0),
        (-math.pi / 2, math.pi / 2, -math.pi),
        (3 * math.pi / 4, -3 * math.pi / 4, math.pi / 2),
    ]

    for current_heading, target_heading, expected_error in test_cases:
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