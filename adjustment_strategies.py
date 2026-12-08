class LoseWeightAdjustment:
    TOLERANCE_LBS = 0.4
    STEP_KCAL = 150

    def suggest(self, actual_change, expected_change):
        diff = actual_change - expected_change
        if diff > self.TOLERANCE_LBS:
            return (-self.STEP_KCAL, "Losing slower than planned: eat 150 fewer calories per day.")
        if diff < -self.TOLERANCE_LBS:
            return (self.STEP_KCAL, "Losing faster than planned: eat 150 more calories per day.")
        return (0, "On track: keep your current calories.")


class GainWeightAdjustment:
    TOLERANCE_LBS = 0.4
    STEP_KCAL = 150

    def suggest(self, actual_change, expected_change):
        diff = actual_change - expected_change
        if diff < -self.TOLERANCE_LBS:
            return (self.STEP_KCAL, "Gaining slower than planned: eat 150 more calories per day.")
        if diff > self.TOLERANCE_LBS:
            return (-self.STEP_KCAL, "Gaining faster than planned: eat 150 fewer calories per day.")
        return (0, "On track: keep your current calories.")


# Adding a new goal type = add a class and one line here. No existing code edited.
STRATEGIES = {
    "lose": LoseWeightAdjustment,
    "gain": GainWeightAdjustment,
}


def get_strategy(goal_type):
    if goal_type not in STRATEGIES:
        raise ValueError(f"Unknown goal type: {goal_type}")
    return STRATEGIES[goal_type]()


def recommend(weights, expected_weekly_change, goal_type):
    """weights: recent weights (lbs) in date order. Returns (kcal_change, message)."""
    if len(weights) < 2:
        return (0, "Not enough data: log at least two weights in the past 7 days.")
    actual_change = weights[-1] - weights[0]
    return get_strategy(goal_type).suggest(actual_change, expected_weekly_change)