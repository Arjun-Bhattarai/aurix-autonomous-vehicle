import math

from app.navigation.waypoint import Waypoint


class PathPlanner:
    def __init__(self, waypoints: list[Waypoint]):
        if not isinstance(waypoints, (list, tuple)):
            raise TypeError(
                f"waypoints must be a list or tuple, got {type(waypoints).__name__}"
            )
        for index, wp in enumerate(waypoints):
            if not isinstance(wp, Waypoint):
                raise TypeError(
                    f"waypoints[{index}] must be a Waypoint, got {type(wp).__name__}"
                )
        self.waypoints: list[Waypoint] = list(waypoints)

    def calculate_path_length(self) -> float:
        total_length = 0.0
        for i in range(len(self.waypoints) - 1):
            wp1 = self.waypoints[i]
            wp2 = self.waypoints[i + 1]
            total_length += math.hypot(wp2.x - wp1.x, wp2.y - wp1.y)
        return float(total_length)

    def calculate_direction(self, index: int) -> float | None:
        if isinstance(index, bool) or not isinstance(index, int):
            raise TypeError(f"index must be an int, got {type(index).__name__}")
        if index < 0 or index >= len(self.waypoints) - 1:
            raise IndexError("Index out of range for direction calculation.")

        wp1 = self.waypoints[index]
        wp2 = self.waypoints[index + 1]
        delta_x = wp2.x - wp1.x
        delta_y = wp2.y - wp1.y

        if delta_x == 0.0 and delta_y == 0.0:
            return None

        return math.atan2(delta_y, delta_x)

    def calculate_direction_to_waypoint(
        self, current_position: tuple[float, float], waypoint_index: int
    ) -> float | None:
        if not isinstance(current_position, tuple) or len(current_position) != 2:
            raise TypeError(
                f"current_position must be a tuple of (x, y), got {type(current_position).__name__}"
            )
        if not all(
            not isinstance(coord, bool) and isinstance(coord, (int, float))
            for coord in current_position
        ):
            raise TypeError(
                "current_position must contain numeric values (int or float)"
            )

        x_curr, y_curr = current_position
        if not (math.isfinite(x_curr) and math.isfinite(y_curr)):
            raise ValueError("current_position coordinates must be finite numbers.")

        if isinstance(waypoint_index, bool) or not isinstance(waypoint_index, int):
            raise TypeError(
                f"waypoint_index must be an int, got {type(waypoint_index).__name__}"
            )
        if waypoint_index < 0 or waypoint_index >= len(self.waypoints):
            raise IndexError("waypoint_index out of range.")

        target = self.waypoints[waypoint_index]
        delta_x = target.x - x_curr
        delta_y = target.y - y_curr

        if delta_x == 0.0 and delta_y == 0.0:
            return None

        return math.atan2(delta_y, delta_x)