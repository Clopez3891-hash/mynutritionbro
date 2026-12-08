import pytest
from adjustment_strategies import get_strategy, recommend


def test_lose_behind_plan_reduces_calories():
    change, _ = recommend([176.0, 175.9], -1.0, "lose")
    assert change == -150


def test_lose_ahead_of_plan_increases_calories():
    change, _ = recommend([176.0, 174.0], -1.0, "lose")
    assert change == 150


def test_on_track_no_change():
    change, _ = recommend([176.0, 175.0], -1.0, "lose")
    assert change == 0


def test_gain_behind_plan_increases_calories():
    change, _ = recommend([150.0, 150.1], 1.0, "gain")
    assert change == 150


def test_gain_ahead_of_plan_reduces_calories():
    change, _ = recommend([150.0, 152.0], 1.0, "gain")
    assert change == -150


def test_not_enough_data():
    change, message = recommend([176.0], -1.0, "lose")
    assert change == 0
    assert "Not enough data" in message


def test_unknown_goal_type_rejected():
    with pytest.raises(ValueError):
        get_strategy("maintain")