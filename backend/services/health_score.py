def calculate_health_score(
    bmi,
    workout_completion,
    hydration,
    sleep
):

    score = 0

    if 18.5 <= bmi <= 24.9:
        score += 25

    score += workout_completion * 0.35
    score += hydration * 0.20
    score += sleep * 0.20

    return round(score)