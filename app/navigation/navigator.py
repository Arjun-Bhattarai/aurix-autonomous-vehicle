import math

from app.control.controller import Controller
from app.navigation.path_planner import PathPlanner
from app.vehicle.interface import VehicleInterface


class Navigator:
    def __init__(
        self,
        path_planner: PathPlanner,
        controller: Controller,
        vehicle: VehicleInterface,
        waypoint_tolerance: float = 0.3,
    ) -> None:
        if path_planner is None or not isinstance(path_planner, PathPlanner):
            raise TypeError("path_planner must be a PathPlanner instance.")
        if controller is None or not isinstance(controller, Controller):
            raise TypeError("controller must be a Controller instance.")
        if vehicle is None or not isinstance(vehicle, VehicleInterface):
            raise TypeError("vehicle must be a VehicleInterface instance.")
        if not path_planner.waypoints:
            raise ValueError("path_planner must contain at least one waypoint.")

        if isinstance(waypoint_tolerance, bool) or not isinstance(
            waypoint_tolerance, (int, float)
        ):
            raise TypeError(
                f"waypoint_tolerance must be a number, got {type(waypoint_tolerance).__name__}"
            )
        tolerance = float(waypoint_tolerance)
        if not math.isfinite(tolerance) or tolerance <= 0.0:
            raise ValueError(
                "waypoint_tolerance must be a positive finite number."
            )

        self.path_planner = path_planner
        self.controller = controller
        self.vehicle = vehicle
        self.waypoint_tolerance: float = tolerance
        self.current_waypoint_index: int = 0

    def has_reached_waypoint(self) -> bool:
        if self.current_waypoint_index >= len(self.path_planner.waypoints):
            return True

        state = self.vehicle.get_state()
        target = self.path_planner.waypoints[self.current_waypoint_index]
        distance = math.hypot(target.x - state.x, target.y - state.y)
        return distance <= self.waypoint_tolerance


    def advance_waypoint(self) -> None:
        if self.current_waypoint_index >= len(self.path_planner.waypoints):
            raise IndexError("Cannot advance waypoint: route is already complete.")
        self.current_waypoint_index += 1