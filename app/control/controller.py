import math
class Controller:
    def compute_heading_error(
        self, current_heading: int | float, target_heading: int | float
    ) -> float:
        current = self._validate_angle(current_heading, "current_heading")
        target = self._validate_angle(target_heading, "target_heading")

        two_pi = 2.0 * math.pi
        current_norm = current % two_pi
        target_norm = target % two_pi

        raw_error = target_norm - current_norm
        return ((raw_error + math.pi) % two_pi) - math.pi

    @staticmethod
    def _validate_angle(value: int | float, name: str) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(value).__name__}")
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value}")
        return float(value)

    
    def __init__(self, kp: int | float = 0.5) -> None:
        self.kp: float = self._validate_gain(kp, "kp")

    def compute_heading_error(
        self, current_heading: int | float, target_heading: int | float
    ) -> float:
        current = self._validate_angle(current_heading, "current_heading")
        target = self._validate_angle(target_heading, "target_heading")

        two_pi = 2.0 * math.pi
        current_norm = current % two_pi
        target_norm = target % two_pi

        raw_error = target_norm - current_norm
        return ((raw_error + math.pi) % two_pi) - math.pi

    def compute_steering(
        self, current_heading: int | float, target_heading: int | float
    ) -> float:
        heading_error = self.compute_heading_error(current_heading, target_heading)
        raw_steering = -(self.kp * heading_error)
        return max(-1.0, min(1.0, raw_steering))

    @staticmethod
    def _validate_angle(value: int | float, name: str) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(value).__name__}")
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value}")
        return float(value)

    @staticmethod
    def _validate_gain(value: int | float, name: str) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(value).__name__}")
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value}")
        if value < 0.0:
            raise ValueError(f"{name} must be non-negative, got {value}")
        if value == 0.0:
            raise ValueError(f"{name} must be positive, got {value}")
        return float(value)