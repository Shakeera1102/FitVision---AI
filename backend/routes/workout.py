from fastapi import APIRouter
from schemas.user_schema import UserProfile
from services.gemini_service import generate_workout
from utils.bmi import calculate_bmi
import json
from database.mongodb import db
from utils.calories import calculate_calories


router = APIRouter()

@router.post("/generate-workout")
async def workout(data: UserProfile):

    bmi = calculate_bmi(
        data.weight,
        data.height
    )
    calories = calculate_calories(
    data.weight,
    data.height,
    data.age
    )

    user_data = {
            "name": data.name,
            "age": data.age,
            "gender": data.gender,
            "height": data.height,
            "weight": data.weight,
            "goal": data.goal,
            "activity_level": data.activity_level,
            "workout_location": data.workout_location,
            "bmi": bmi
        }
    print(db.name)
    print(db)
    db.users.update_one(
    {"name": data.name},
    {"$set": user_data},
    upsert=True
)

    prompt = f"""
You are an elite AI fitness coach.

Analyze the user profile and provide a complete fitness report for 6 days.

User Details:
Name: {data.name}
Age: {data.age}
Gender: {data.gender}
Weight: {data.weight} kg
Height: {data.height} cm
BMI: {bmi}
Goal: {data.goal}
Activity Level: {data.activity_level}
Workout Location: {data.workout_location}

First provide:

1. Fitness Analysis
   - Write a professional paragraph analyzing the user's current condition.

2. Goal Assessment
   - Explain the goal and expected challenges.

3. Key Recommendations
   - Return 5-8 important recommendations.

4. Daily Lifestyle Schedule
   - Morning routine
   - Workout timing
   - Water intake
   - Sleep timing

5. Motivation Message
   - Write a short motivating paragraph.

After that generate a detailed 6-day workout plan.

For each day include:
- Day
- Focus
- Exercises
- Sets
- Reps

Return ONLY valid JSON.

Format:

{{
    "fitness_analysis": "",
    "goal_assessment": "",
    "key_recommendations": [
        ""
    ],
    "daily_schedule": [
        ""
    ],
    "motivation": "",
    "timeline": "4 months",
    "workout_plan": [
        {{
            "day": "Monday",
            "focus": "Full Body Strength",
            "exercises": [
                {{
                    "name": "Squats",
                    "sets": 3,
                    "reps": "12"
                }}
            ]
        }}
    ]
}}

Return only JSON.
No markdown.
No explanations outside JSON.
"""
    try:
        result = generate_workout(prompt)

    except Exception as e:
        print(e)

        return {
            "status": "error",
            "message": str(e)
        }

    if result is None:
        return {
            "status": "error",
            "message": "Gemini unavailable"
        }

    try:
        workout_data = json.loads(result)
        for day in workout_data.get("workout_plan", []):
            if day.get("focus", "").lower() == "rest day" and not day.get("exercises"):
                day["exercises"] = [
                    {
                        "name": "Walking",
                        "sets": 1,
                        "reps": "30 minutes"
                    },
                    {
                        "name": "Stretching",
                        "sets": 1,
                        "reps": "15 minutes"
                    }
                ]

        workout_data["bmi"] = bmi
        workout_data["calories"] = calories

        return workout_data

    except Exception as e:
        print("JSON Parse Error:", e)

        return {
            "bmi": bmi,
            "calories": calories,
            "timeline": "4 months",
            "workout_plan": []
        }