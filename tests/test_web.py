from datetime import date, timedelta

import pytest

import app as app_module
import database


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


def add_weight(client, log_date, weight):
    return client.post("/weight", data={"log_date": log_date, "weight": str(weight)})


def goal_form(goal_date, goal_weight="165"):
    return {"goal_weight": goal_weight, "goal_date": goal_date, "height_in": "71",
            "age": "30", "sex": "m", "activity": "400"}


def test_weight_page_loads(client):
    response = client.get("/weight")
    assert response.status_code == 200
    assert b"Weight Log" in response.data


def test_weight_history_filters_by_date(client):
    add_weight(client, "2026-11-20", 178)
    add_weight(client, "2026-11-22", 177)
    add_weight(client, "2026-11-23", 176)
    response = client.get("/weight?start=2026-11-21&end=2026-11-22")
    assert b"2026-11-22" in response.data
    assert b"2026-11-20" not in response.data
    assert b"2026-11-23" not in response.data


def test_weight_history_rejects_start_after_end(client):
    response = client.get("/weight?start=2026-11-23&end=2026-11-20")
    assert b"Start date must be on or before end date" in response.data


def test_goal_requires_a_logged_weight(client):
    future = (date.today() + timedelta(days=55)).isoformat()
    response = client.post("/goal", data=goal_form(future))
    assert b"Log your weight first" in response.data


def test_goal_shows_daily_target(client):
    add_weight(client, date.today().isoformat(), 176)
    future = (date.today() + timedelta(days=55)).isoformat()
    response = client.post("/goal", data=goal_form(future))
    # BMR 1780 + activity 400 - 700/day deficit = 1480
    assert b"1480" in response.data


def test_goal_rejects_past_date(client):
    add_weight(client, date.today().isoformat(), 176)
    past = (date.today() - timedelta(days=1)).isoformat()
    response = client.post("/goal", data=goal_form(past))
    assert b"Goal date must be in the future" in response.data


def test_goal_shows_weekly_suggestion(client):
    add_weight(client, (date.today() - timedelta(days=6)).isoformat(), 177.4)
    add_weight(client, date.today().isoformat(), 176.0)
    future = (date.today() + timedelta(days=55)).isoformat()
    response = client.post("/goal", data=goal_form(future))
    assert b"On track" in response.data