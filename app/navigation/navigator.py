import math

from app.control.controller import Controller
from app.navigation.path_planner import PathPlanner
from app.vehicle.interface import VehicleInterface
from app.schemas.telemetry import VehicleTelemetry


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
        self.target_speed: float = 2.0  # m/s, can be adjusted as needed

    def advance_waypoint(self) -> None:
        if self.current_waypoint_index >= len(self.path_planner.waypoints):
            raise IndexError("Cannot advance waypoint: route is already complete.")
        self.current_waypoint_index += 1

    def is_route_complete(self) -> bool:
        return self.current_waypoint_index >= len(self.path_planner.waypoints)    

    def has_reached_waypoint(self, state: VehicleTelemetry | None = None) -> bool:
        if self.is_route_complete():
            return True

        if state is None:
            current_state = self.vehicle.get_state()
        else:
            if not isinstance(state, VehicleTelemetry):
                raise TypeError(
                    f"state must be VehicleTelemetry or None, got {type(state).__name__}"
                )
            current_state = state

        target = self.path_planner.waypoints[self.current_waypoint_index]
        distance = math.hypot(target.x - current_state.x, target.y - current_state.y)
        return distance <= self.waypoint_tolerance

    def update(self) -> None:
        state = self.vehicle.get_state()

        if getattr(state, "emergency_stopped", False) or getattr(
            state, "communication_timed_out", False
        ):
            self.vehicle.set_throttle(0.0)
            self.vehicle.set_brake(True)
            return

        if self.is_route_complete():
            self.vehicle.set_throttle(0.0)
            self.vehicle.set_brake(True)
            return

        while not self.is_route_complete() and self.has_reached_waypoint(state):
            self.advance_waypoint()

        if self.is_route_complete():
            self.vehicle.set_throttle(0.0)
            self.vehicle.set_brake(True)
            return

        target_heading = self.path_planner.calculate_direction_to_waypoint(
            (state.x, state.y), self.current_waypoint_index
        )
        if target_heading is None:
            self.vehicle.set_throttle(0.0)
            self.vehicle.set_brake(True)
            return

        steering_command = self.controller.compute_steering(
            current_heading=state.heading, target_heading=target_heading
        )

        self.vehicle.set_brake(False)
        self.vehicle.set_steering(steering_command)
        self.vehicle.set_throttle(self.target_speed)
        