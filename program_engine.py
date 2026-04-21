def generate_plan(level, goal, injury, days, age):

    if level == "beginner":
        sets, reps, split = 3, 10, "Full Body"
    elif level == "intermediate":
        sets, reps, split = 4, 12, "Upper/Lower"
    else:
        sets, reps, split = 5, 8, "Push/Pull/Legs"

    if goal == "weight_loss":
        reps += 3
    elif goal == "strength":
        reps -= 2

    warnings = []
    if injury == "knee":
        warnings.append("Avoid squats")
    elif injury == "shoulder":
        warnings.append("Avoid heavy shoulder press")

    return {
        "sets": sets,
        "reps": reps,
        "split": split,
        "warnings": warnings
    }


def build_workout_session():
    return [
        {"name": "Bicep Curl", "sets": 2, "reps": 10},
        {"name": "Shoulder Press", "sets": 2, "reps": 10},
          {"name": "Push Up", "sets": 2, "reps": 10},
        {"name": "Squat", "sets": 2, "reps": 10}
    ]