def calculate_calories(weight, height, age):

    bmr = (
        10 * weight +
        6.25 * height -
        5 * age +
        5
    )

    return round(bmr)