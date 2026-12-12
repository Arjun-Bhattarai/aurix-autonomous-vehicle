import time

import pytest

from app.control.controller import Controller
from app.navigation.navigator import Navigator
from app.navigation.path_planner import PathPlanner
from app.navigation.waypoint import Waypoint
from app.schemas.telemetry import VehicleTelemetry
from app.vehicle.simulator import SimulatedVehicle


def _make_components() -> tuple[PathPlanner, Controller, SimulatedVehicle]:
    waypoints = [Waypoint(x=0.0, y=0.0), Waypoint(x=1.0, y=1.0)]
    return PathPlanner(waypoints), Controller(), SimulatedVehicle()


def test_navigator_initialization():
    path_planner, controller, vehicle = _make_components()

    navigator = Navigator(path_planner, controller, vehicle)
    assert navigator.path_planner is path_planner
    assert navigator.controller is controller
    assert navigator.vehicle is vehicle
    assert navigator.waypoint_tolerance == 0.3
    assert navigator.current_waypoint_index == 0

    custom_nav = Navigator(path_planner, controller, vehicle, waypoint_tolerance=0.5)
    assert custom_nav.waypoint_tolerance == 0.5


def test_navigator_rejects_invalid_dependencies():
    path_planner, controller, vehicle = _make_components()

    with pytest.raises(TypeError):
        Navigator(None, controller, vehicle)

    with pytest.raises(TypeError):
        Navigator(path_planner, None, vehicle)

    with pytest.raises(TypeError):
        Navigator(path_planner, controller, None)

    with pytest.raises(ValueError):
        Navigator(PathPlanner([]), controller, vehicle)


@pytest.mark.parametrize(
    ("bad_tolerance", "expected_error"),
    [
        (True, TypeError),
        (False, TypeError),
        ("0.3", TypeError),
        (0.0, ValueError),
        (-0.2, ValueError),
        (float("nan"), ValueError),
        (float("inf"), ValueError),
    ],
)
def test_navigator_rejects_invalid_tolerance(bad_tolerance, expected_error):
    path_planner, controller, vehicle = _make_components()

    with pytest.raises(expected_error):
        Navigator(path_planner, controller, vehicle, waypoint_tolerance=bad_tolerance)

def advance_waypoint(self) -> None:
        if self.current_waypoint_index >= len(self.path_planner.waypoints):
            raise IndexError("Route is already complete.")
        self.current_waypoint_index += 1   

def test_advance_waypoint_increments_index():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
        Waypoint(x=1.0, y=0.0),
        Waypoint(x=2.0, y=0.0),
    ]
    navigator = Navigator(PathPlanner(waypoints), Controller(), SimulatedVehicle())

    navigator.advance_waypoint()

    assert navigator.current_waypoint_index == 1

def test_advance_waypoint_raises_error_when_route_is_complete():
    waypoints = [Waypoint(x=0.0, y=0.0)]
    navigator = Navigator(PathPlanner(waypoints), Controller(), SimulatedVehicle())

    navigator.advance_waypoint()

    with pytest.raises(IndexError):
        navigator.advance_waypoint() 

def test_is_route_complete_before_and_after_final_waypoint():
    waypoints = [Waypoint(x=0.0, y=0.0)]
    navigator = Navigator(PathPlanner(waypoints), Controller(), SimulatedVehicle())

    assert not navigator.is_route_complete()

    navigator.advance_waypoint()

    assert navigator.is_route_complete()          


def test_is_route_complete_returns_false_when_waypoints_remain():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
        Waypoint(x=1.0, y=0.0),
    ]
    navigator = Navigator(PathPlanner(waypoints), Controller(), SimulatedVehicle())

    assert not navigator.is_route_complete()

    navigator.advance_waypoint()

    assert not navigator.is_route_complete()

def test_update_advances_to_next_waypoint_when_within_tolerance():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
        Waypoint(x=1.0, y=1.0),
    ]
    vehicle = SimulatedVehicle()
    vehicle.x = 0.1
    vehicle.y = 0.1

    navigator = Navigator(
        PathPlanner(waypoints),
        Controller(),
        vehicle,
        waypoint_tolerance=0.5,
    )

    navigator.update()

    assert navigator.current_waypoint_index == 1

def test_update_does_not_advance_when_outside_tolerance():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
        Waypoint(x=1.0, y=1.0),
    ]
    vehicle = SimulatedVehicle()
    vehicle.x = 2.0
    vehicle.y = 2.0

    navigator = Navigator(
        PathPlanner(waypoints),
        Controller(),
        vehicle,
        waypoint_tolerance=0.5,
    )

    navigator.update()

    assert navigator.current_waypoint_index == 0    

def test_update_stops_vehicle_when_final_waypoint_reached():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
    ]
    vehicle = SimulatedVehicle()
    vehicle.x = 0.1
    vehicle.y = 0.1
    vehicle.throttle = 1.0

    navigator = Navigator(
        PathPlanner(waypoints),
        Controller(),
        vehicle,
        waypoint_tolerance=0.5,
    )

    navigator.update()

    assert navigator.current_waypoint_index == 1
    assert vehicle.throttle == 0.0
    assert vehicle.brake is True

def test_update_sets_steering_toward_target_waypoint():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
        Waypoint(x=1.0, y=1.0),
    ]
    vehicle = SimulatedVehicle()
    vehicle.x = 0.0
    vehicle.y = 0.0
    vehicle.heading = 0.0

    navigator = Navigator(
        PathPlanner(waypoints),
        Controller(),
        vehicle,
        waypoint_tolerance=0.5,
    )

    navigator.update()

    assert navigator.current_waypoint_index == 1
    assert vehicle.steering < 0.0  

def test_update_sets_positive_steering_toward_right_waypoint():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
        Waypoint(x=1.0, y=-1.0),
    ]
    vehicle = SimulatedVehicle()
    vehicle.x = 0.0
    vehicle.y = 0.0
    vehicle.heading = 0.0

    navigator = Navigator(
        PathPlanner(waypoints),
        Controller(),
        vehicle,
        waypoint_tolerance=0.5,
    )

    navigator.update()

    assert navigator.current_waypoint_index == 1
    assert vehicle.steering > 0.0

def test_update_does_not_apply_throttle_during_emergency_stop():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
        Waypoint(x=1.0, y=1.0),
    ]
    vehicle = SimulatedVehicle()
    vehicle.x = 0.0
    vehicle.y = 0.0
    vehicle.heading = 0.0
    vehicle.emergency_stop()

    navigator = Navigator(
        PathPlanner(waypoints),
        Controller(),
        vehicle,
        waypoint_tolerance=0.5,
    )

    navigator.update()

    assert vehicle.throttle == 0.0
    assert vehicle.brake is True
    assert vehicle.emergency_stopped is True

def test_update_respects_emergency_stop():
    waypoints = [
        Waypoint(x=2.0, y=2.0),
        Waypoint(x=1.0, y=1.0),
    ]
    vehicle = SimulatedVehicle()
    vehicle.x = 0.0
    vehicle.y = 0.0
    vehicle.heading = 0.0
    vehicle.emergency_stop()

    navigator = Navigator(
        PathPlanner(waypoints),
        Controller(),
        vehicle,
        waypoint_tolerance=0.5,
    )

    navigator.update()

    assert vehicle.throttle == 0.0
    assert vehicle.brake is True
    assert vehicle.emergency_stopped is True

def test_update_respects_communication_timeout():
    waypoints = [
        Waypoint(x=2.0, y=2.0),
        Waypoint(x=1.0, y=1.0),
    ]
    vehicle = SimulatedVehicle()
    vehicle.x = 0.0
    vehicle.y = 0.0
    vehicle.heading = 0.0
    vehicle.last_command_time -= vehicle.command_timeout + 1.0
    vehicle.update()

    navigator = Navigator(
        PathPlanner(waypoints),
        Controller(),
        vehicle,
        waypoint_tolerance=0.5,
    )

    navigator.update()

    state = vehicle.get_state()
    assert vehicle.throttle == 0.0
    assert vehicle.brake is True
    assert state.communication_timed_out is True   

def test_navigator_accepts_custom_target_speed():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
        Waypoint(x=1.0, y=1.0),
    ]
    vehicle = SimulatedVehicle()
    vehicle.x = 0.0
    vehicle.y = 0.0
    vehicle.heading = 0.0

    custom_speed = 5.0
    navigator = Navigator(
        PathPlanner(waypoints),
        Controller(),
        vehicle,
        waypoint_tolerance=0.5,
        target_speed=custom_speed,
    )

    assert navigator.target_speed == custom_speed

def test_navigator_rejects_invalid_target_speed():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
        Waypoint(x=1.0, y=1.0),
    ]
    vehicle = SimulatedVehicle()
    vehicle.x = 0.0
    vehicle.y = 0.0
    vehicle.heading = 0.0

    with pytest.raises(ValueError):
        Navigator(
            PathPlanner(waypoints),
            Controller(),
            vehicle,
            waypoint_tolerance=0.5,
            target_speed=-1.0,
        )

    with pytest.raises(ValueError):
        Navigator(
            PathPlanner(waypoints),
            Controller(),
            vehicle,
            waypoint_tolerance=0.5,
            target_speed=float("inf"),
        )

    with pytest.raises(ValueError):
        Navigator(
            PathPlanner(waypoints),
            Controller(),
            vehicle,
            waypoint_tolerance=0.5,
            target_speed=float("nan"),
        )

def test_update_applies_custom_target_speed():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
        Waypoint(x=1.0, y=1.0),
    ]
    vehicle = SimulatedVehicle()
    vehicle.x = 0.0
    vehicle.y = 0.0
    vehicle.heading = 0.0

    custom_speed = 0.75
    navigator = Navigator(
        PathPlanner(waypoints),
        Controller(),
        vehicle,
        waypoint_tolerance=0.5,
        target_speed=custom_speed,
    )

    navigator.update()

    assert navigator.target_speed == pytest.approx(custom_speed)
    assert vehicle.throttle > 0.0
    assert vehicle.brake is False
    assert vehicle.throttle == pytest.approx(custom_speed)

def test_update_stops_vehicle_when_disconnected():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
        Waypoint(x=1.0, y=1.0),
    ]
    vehicle = SimulatedVehicle(command_timeout=2.0)
    vehicle.x = 0.0
    vehicle.y = 0.0
    vehicle.heading = 0.0
    vehicle.last_command_time = time.monotonic() - (vehicle.command_timeout + 1.0)

    navigator = Navigator(
        PathPlanner(waypoints),
        Controller(),
        vehicle,
        waypoint_tolerance=0.5,
    )

    navigator.update()

    assert vehicle.get_state().is_connected is False
    assert vehicle.throttle == 0.0
    assert vehicle.brake is True

def test_update_stops_vehicle_when_disconnected():
    waypoints = [
        Waypoint(x=0.0, y=0.0),
        Waypoint(x=1.0, y=1.0),
    ]
    vehicle = SimulatedVehicle(command_timeout=2.0)
    vehicle.x = 0.0
    vehicle.y = 0.0
    vehicle.heading = 0.0
    vehicle.last_command_time = time.monotonic() - (vehicle.command_timeout + 1.0)

    navigator = Navigator(
        PathPlanner(waypoints),
        Controller(),
        vehicle,
        waypoint_tolerance=0.5,
    )

    navigator.update()

    assert vehicle.get_state().is_connected is False
    assert vehicle.throttle == 0.0
    assert vehicle.brake is True   