"""MyNutritionBro - log weight and food, set a goal, and get calorie suggestions."""
from datetime import date, datetime

from flask import Flask, redirect, render_template, request, url_for

import database
from calorie_calculator import CalorieCalculator
from goal_service import GoalService
from weight_repository import SqliteWeightRepository

app = Flask(__name__)
database.init_db()


def get_goal_service():
    """Build the service on the same database as the weight log."""
    return GoalService(SqliteWeightRepository(database.DB_PATH), CalorieCalculator())


def parse_date(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
    except ValueError:
        return None


def parse_optional_date(text):
    text = (text or "").strip()
    if not text:
        return None
    parsed = parse_date(text)
    if parsed is None:
        raise ValueError("Please enter valid dates for the filter.")
    return date.fromisoformat(parsed)


@app.route("/")
def home():
    return redirect(url_for("weight"))


@app.route("/weight", methods=["GET", "POST"])
def weight():
    error = None
    form = {"log_date": date.today().isoformat(), "weight": ""}
    if request.method == "POST":
        form = {"log_date": request.form.get("log_date", "").strip(),
                "weight": request.form.get("weight", "").strip()}
        log_date = parse_date(form["log_date"])
        try:
            value = float(form["weight"])
        except ValueError:
            value = None
        if log_date is None:
            error = "Please enter a valid date."
        elif value is None or not 0 < value <= 1000:
            error = "Weight must be a number greater than 0 and at most 1000."
        else:
            database.add_weight(log_date, value)
            return redirect(url_for(
                "weight",
                sort=request.args.get("sort", "newest"),
                start=request.args.get("start") or None,
                end=request.args.get("end") or None,
            ))
    sort = request.args.get("sort", "newest")
    start_text = request.args.get("start", "").strip()
    end_text = request.args.get("end", "").strip()
    service = get_goal_service()
    try:
        entries = service.history(parse_optional_date(start_text),
                                  parse_optional_date(end_text))
    except ValueError as err:
        error = error or str(err)
        entries = service.history()
    if sort == "oldest":
        entries = list(reversed(entries))
    return render_template("weight.html", entries=entries, error=error, form=form,
                           sort=sort, start=start_text, end=end_text)


@app.route("/goal", methods=["GET", "POST"])
def goal():
    error = None
    result = None
    defaults = {"goal_weight": "", "goal_date": "", "height_in": "",
                "age": "", "sex": "m", "activity": "400"}
    form = dict(defaults)
    if request.method == "POST":
        form = {key: request.form.get(key, default).strip()
                for key, default in defaults.items()}
        try:
            goal_lbs = float(form["goal_weight"])
            height_in = float(form["height_in"])
            age = int(form["age"])
            activity = float(form["activity"])
        except ValueError:
            error = "Please enter valid numbers in every field."
        else:
            goal_date_text = parse_date(form["goal_date"])
            if goal_date_text is None:
                error = "Please enter a valid goal date."
            else:
                goal_date = date.fromisoformat(goal_date_text)
                service = get_goal_service()
                try:
                    target = service.daily_target(goal_lbs, goal_date, height_in,
                                                  age, form["sex"], activity)
                    change, message = service.weekly_suggestion(goal_lbs, goal_date)
                    result = {"target": target, "change": change, "message": message,
                              "adjusted": target + change,
                              "current": service.latest_weight()}
                except ValueError as err:
                    error = str(err)
    return render_template("goal.html", form=form, error=error, result=result)


@app.route("/food", methods=["GET", "POST"])
def food():
    error = None
    form = {"log_date": date.today().isoformat(), "food_name": "", "calories": ""}
    if request.method == "POST":
        form = {"log_date": request.form.get("log_date", "").strip(),
                "food_name": request.form.get("food_name", "").strip(),
                "calories": request.form.get("calories", "").strip()}
        log_date = parse_date(form["log_date"])
        try:
            calories = int(form["calories"])
        except ValueError:
            calories = None
        if log_date is None:
            error = "Please enter a valid date."
        elif not form["food_name"]:
            error = "Food name cannot be empty."
        elif calories is None or not 0 < calories <= 10000:
            error = "Calories must be a whole number between 1 and 10,000."
        else:
            database.add_food(log_date, form["food_name"], calories)
            return redirect(url_for("food"))
    return render_template("food.html", entries=database.get_foods(), error=error, form=form)


if __name__ == "__main__":
    app.run(debug=True)