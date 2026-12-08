from datetime import date, timedelta

from adjustment_strategies import recommend


class GoalService:
    """Coordinates weight data and calorie math. Receives its dependencies."""

    def __init__(self, repository, calculator):
        self.repository = repository
        self.calculator = calculator

    def log_weight(self, entry_date, lbs):
        date.fromisoformat(entry_date)  # raises ValueError for bad formats
        if lbs <= 0:
            raise ValueError("Weight must be positive")
        self.repository.add(entry_date, lbs)

    def latest_weight(self):
        entries = self.repository.all()
        if not entries:
            raise ValueError("Log your weight first")
        return entries[-1]["lbs"]

    def daily_target(self, goal_lbs, goal_date, height_in, age, sex,
                     activity_kcal, today=None):
        today = today or date.today()
        current = self.latest_weight()
        bmr = self.calculator.bmr(current, height_in, age, sex)
        days_left = (goal_date - today).days
        return self.calculator.daily_target(
            current, goal_lbs, days_left, bmr, activity_kcal
        )

    def history(self, start=None, end=None):
        """Weight entries, newest first. start and end are optional date objects."""
        if start and end and start > end:
            raise ValueError("Start date must be on or before end date")
        entries = self.repository.all()
        if start:
            entries = [e for e in entries if date.fromisoformat(e["date"]) >= start]
        if end:
            entries = [e for e in entries if date.fromisoformat(e["date"]) <= end]
        return list(reversed(entries))

    def recent_weights(self, today, days=7):
        cutoff = today - timedelta(days=days)
        return [
            e["lbs"]
            for e in self.repository.all()
            if date.fromisoformat(e["date"]) >= cutoff
        ]

    def weekly_suggestion(self, goal_lbs, goal_date, today=None):
        today = today or date.today()
        current = self.latest_weight()
        days_left = (goal_date - today).days
        expected = self.calculator.weekly_expected_change(current, goal_lbs, days_left)
        goal_type = "lose" if goal_lbs < current else "gain"
        return recommend(self.recent_weights(today), expected, goal_type)