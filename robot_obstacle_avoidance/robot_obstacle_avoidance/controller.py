"""Pure obstacle-avoidance decision logic, independent from ROS."""

from dataclasses import dataclass
import math
from typing import Iterable


@dataclass(frozen=True)
class MotionCommand:
    """Linear and angular velocity command."""

    linear: float
    angular: float
    state: str


def finite_min(values: Iterable[float], fallback: float) -> float:
    """Return the smallest finite positive range reading."""
    valid = [value for value in values if math.isfinite(value) and value > 0.0]
    return min(valid, default=fallback)


def decide_motion(
    front: float,
    left: float,
    right: float,
    obstacle_distance: float,
    forward_speed: float,
    turn_speed: float,
) -> MotionCommand:
    """Choose forward motion or turn toward the side with more free space."""
    if front >= obstacle_distance:
        return MotionCommand(forward_speed, 0.0, 'FORWARD')

    if left >= right:
        return MotionCommand(0.0, turn_speed, 'TURN_LEFT')
    return MotionCommand(0.0, -turn_speed, 'TURN_RIGHT')

