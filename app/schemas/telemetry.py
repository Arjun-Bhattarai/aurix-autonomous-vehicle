from typing import Literal
import math
from pydantic import BaseModel, Field, field_validator


class VehicleTelemetry(BaseModel):
    speed: float = Field(ge=-100.0, le=100.0, description="Vehicle speed in meters per second")
    steering: float = Field(ge=-1.0, le=1.0, description="Steering angle between -1.0 (left) and 1.0 (right)")
    throttle: float = Field(ge=-1.0, le=1.0, description="Throttle between -1.0 (reverse) and 1.0 (forward)")
    brake: bool = Field(default=False, description="True if the brake is engaged, False otherwise")
    is_connected: bool = Field(default=False, description="True if the vehicle is connected, False otherwise")
    mode: Literal["simulation", "hardware"]
    emergency_stopped: bool = Field(default=False, description="True if the vehicle is in an emergency stop state, False otherwise")
    communication_timed_out: bool = Field(default=False, description="True if the vehicle has experienced a communication timeout, False otherwise")
    heading: float = Field(default=0.0,ge=-math.pi,le=math.pi,description="Vehicle heading in radians")

    x: float = Field(default=0.0)
    y: float = Field(default=0.0)

    @field_validator("x", "y", mode="before")
    @classmethod
    def validate_coordinate(cls, value: object, info) -> float:
     if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(
            f"{info.field_name} must be a non-boolean number, got {type(value).__name__}"
        )
     numeric_value = float(value)
     if not math.isfinite(numeric_value):
        raise ValueError(f"{info.field_name} must be finite, got {value}")
     return numeric_value