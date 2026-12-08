from datetime import date

import pytest
from calorie_calculator import CalorieCalculator
from goal_service import GoalService
from weight_repository import InMemoryWeightRepository

TODAY = date(2026, 11, 23)
GOAL_DATE = date(2027, 1, 17)  # exactly 55 days after TODAY


def make_service(entries=None):
    return GoalService(InMemoryWeightRepository(entries), CalorieCalculator())


def test_daily_target_for_weight_loss():
    service = make_service([{"date": "2026-11-23", "lbs": 176.0}])
    # BMR 1780 + activity 400 - 700/day deficit = 1480
    assert service.daily_target(165, GOAL_DATE, 71, 30, "m", 400, today=TODAY) == 1480


def test_daily_target_rejects_past_goal_date():
    service = make_service([{"date": "2026-11-23", "lbs": 176.0}])
    with pytest.raises(ValueError):
        service.daily_target(165, date(2026, 11, 20), 71, 30, "m", 400, today=TODAY)


def test_daily_target_requires_a_logged_weight():
    with pytest.raises(ValueError):
        make_service().daily_target(165, GOAL_DATE, 71, 30, "m", 400, today=TODAY)


def test_log_weight_saves_entry():
    service = make_service()
    service.log_weight("2026-11-23", 176.0)
    assert service.latest_weight() == 176.0


def test_log_weight_rejects_negative():
    with pytest.raises(ValueError):
        make_service().log_weight("2026-11-23", -1)


def test_log_weight_rejects_bad_date_format():
    with pytest.raises(ValueError):
        make_service().log_weight("11/23/2026", 176.0)

def test_history_is_newest_first():
    service = make_service([
        {"date": "2026-11-20", "lbs": 178.0},
        {"date": "2026-11-22", "lbs": 177.0},
        {"date": "2026-11-23", "lbs": 176.0},
    ])
    assert [e["date"] for e in service.history()] == [
        "2026-11-23", "2026-11-22", "2026-11-20"
    ]


def test_history_filters_by_start_and_end():
    service = make_service([
        {"date": "2026-11-20", "lbs": 178.0},
        {"date": "2026-11-22", "lbs": 177.0},
        {"date": "2026-11-23", "lbs": 176.0},
    ])
    result = service.history(start=date(2026, 11, 21), end=date(2026, 11, 22))
    assert [e["date"] for e in result] == ["2026-11-22"]


def test_history_with_no_entries_returns_empty_list():
    assert make_service().history() == []


def test_history_rejects_start_after_end():
    with pytest.raises(ValueError):
        make_service().history(start=date(2026, 11, 23), end=date(2026, 11, 20))


def test_weekly_suggestion_losing_too_slowly():
    service = make_service([
        {"date": "2026-11-17", "lbs": 177.0},
        {"date": "2026-11-23", "lbs": 176.8},
    ])
    change, _ = service.weekly_suggestion(165, GOAL_DATE, today=TODAY)
    assert change == -150


def test_weekly_suggestion_losing_too_fast():
    service = make_service([
        {"date": "2026-11-17", "lbs": 178.0},
        {"date": "2026-11-23", "lbs": 176.0},
    ])
    change, _ = service.weekly_suggestion(165, GOAL_DATE, today=TODAY)
    assert change == 150


def test_weekly_suggestion_on_track():
    service = make_service([
        {"date": "2026-11-17", "lbs": 177.4},
        {"date": "2026-11-23", "lbs": 176.0},
    ])
    change, _ = service.weekly_suggestion(165, GOAL_DATE, today=TODAY)
    assert change == 0


def test_weekly_suggestion_needs_two_recent_weights():
    service = make_service([{"date": "2026-11-23", "lbs": 176.0}])
    change, message = service.weekly_suggestion(165, GOAL_DATE, today=TODAY)
    assert change == 0
    assert "Not enough data" in message