import pytest
from pydantic import ValidationError

from app.schemas.telemetry import VehicleTelemetry

VALID_COORDINATE_PAIRS = [
    (2.5, -3.0, 2.5, -3.0),
    (0, 0, 0.0, 0.0),
]

BAD_COORDINATE_VALUES = [
    True,
    False,
    "hello",
    float("nan"),
    float("inf"),
    float("-inf"),
]


def test_vehicle_telemetry_model():
    telemetry_data = {
        "speed": 10.5,
        "steering": 0.5,
        "throttle": 0.8,
        "mode": "simulation",
    }
    telemetry = VehicleTelemetry(**telemetry_data)

    assert telemetry.speed == pytest.approx(10.5)
    assert telemetry.steering == pytest.approx(0.5)
    assert telemetry.throttle == pytest.approx(0.8)
    assert telemetry.brake is False
    assert telemetry.is_connected is False
    assert telemetry.mode == "simulation"

    reverse_telemetry = VehicleTelemetry(
        speed=-1.0,
        steering=0.0,
        throttle=-0.5,
        brake=False,
        is_connected=False,
        mode="simulation",
    )
    assert reverse_telemetry.speed == pytest.approx(-1.0)

    with pytest.raises(ValidationError):
        VehicleTelemetry(
            speed=-101.0,
            steering=0.0,
            throttle=0.0,
            brake=False,
            is_connected=False,
            mode="simulation",
        )

    with pytest.raises(ValidationError):
        VehicleTelemetry(
            speed=0.0,
            steering=2.0,
            throttle=0.0,
            brake=False,
            is_connected=False,
            mode="simulation",
        )

    with pytest.raises(ValidationError):
        VehicleTelemetry(
            speed=0.0,
            steering=0.0,
            throttle=-2.0,
            brake=False,
            is_connected=False,
            mode="simulation",
        )

    with pytest.raises(ValidationError):
        VehicleTelemetry(
            speed=0.0,
            steering=0.0,
            throttle=0.0,
            mode="drone",
        )


@pytest.mark.parametrize("x_in, y_in, x_exp, y_exp", VALID_COORDINATE_PAIRS)
def test_vehicle_telemetry_valid_coordinates(x_in, y_in, x_exp, y_exp):
    telemetry = VehicleTelemetry(
        speed=0.0,
        steering=0.0,
        throttle=0.0,
        mode="simulation",
        x=x_in,
        y=y_in,
    )
    assert telemetry.x == pytest.approx(x_exp)
    assert telemetry.y == pytest.approx(y_exp)


@pytest.mark.parametrize("field_name", ["x", "y"])
@pytest.mark.parametrize("bad_value", BAD_COORDINATE_VALUES)
def test_vehicle_telemetry_rejects_bad_values_on_both_axes(field_name, bad_value):
    payload = {
        "speed": 0.0,
        "steering": 0.0,
        "throttle": 0.0,
        "mode": "simulation",
        field_name: bad_value,
    }
    with pytest.raises(ValidationError) as exc_info:
        VehicleTelemetry(**payload)

    errors = exc_info.value.errors()
    assert any(err["loc"] == (field_name,) for err in errors)