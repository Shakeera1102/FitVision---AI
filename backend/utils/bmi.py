# utils/bmi.py

def calculate_bmi(weight, height):

    height_m = height / 100

    return round(
        weight / (height_m ** 2),
        2
    )