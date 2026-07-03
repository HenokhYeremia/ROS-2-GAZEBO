"""Unit tests for obstacle-avoidance decision logic."""

import math

from robot_obstacle_avoidance.controller import decide_motion, finite_min


def test_moves_forward_when_front_is_clear():
    command = decide_motion(2.0, 1.0, 1.0, 0.8, 0.35, 0.9)
    assert command.state == 'FORWARD'
    assert command.linear == 0.35
    assert command.angular == 0.0


def test_turns_left_when_left_side_is_clearer():
    command = decide_motion(0.4, 2.0, 0.7, 0.8, 0.35, 0.9)
    assert command.state == 'TURN_LEFT'
    assert command.linear == 0.0
    assert command.angular > 0.0


def test_turns_right_when_right_side_is_clearer():
    command = decide_motion(0.4, 0.5, 1.5, 0.8, 0.35, 0.9)
    assert command.state == 'TURN_RIGHT'
    assert command.angular < 0.0


def test_finite_min_ignores_invalid_readings():
    assert finite_min([math.inf, math.nan, -1.0, 1.2, 0.7], 10.0) == 0.7
    assert finite_min([math.inf, math.nan], 10.0) == 10.0

