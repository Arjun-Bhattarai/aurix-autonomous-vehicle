import pytest

from app.control.controller import Controller
from app.navigation.navigator import Navigator
from app.navigation.path_planner import PathPlanner
from app.navigation.waypoint import Waypoint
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
     