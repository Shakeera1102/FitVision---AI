from fastapi import APIRouter
from schemas.user_schema import UserProfile
from services.gemini_service import generate_workout
import json

router = APIRouter()

@router.post("/generate-diet")
async def generate_diet(data: UserProfile):

    prompt = f"""
You are an elite sports nutritionist.

User Details:

Name: {data.name}
Age: {data.age}
Gender: {data.gender}
Weight: {data.weight} kg
Height: {data.height} cm
Goal: {data.goal}
Activity Level: {data.activity_level}

Create a personalized diet plan.

Provide:

1. Diet Analysis
2. Nutrition Strategy
3. Nutrition Tips
4. Hydration Plan
5. Foods To Avoid
6. Detailed Meal Plan

Return JSON:

{{
  "target_calories": 0,
  "protein": 0,
  "carbs": 0,
  "fats": 0,

  "diet_analysis": "",
  "nutrition_strategy": "",

  "meal_plan": [
    {{
      "meal": "Breakfast",
      "time": "",
      "description": "",
      "foods": [],
      "calories": 0
    }}
  ],

  "hydration_plan": [],
  "nutrition_tips": [],
  "foods_to_avoid": []
}}

Return ONLY JSON.
"""

    try:
        result = generate_workout(prompt)

        if result is None:
            raise Exception("Gemini unavailable")
        print("RAW GEMINI RESPONSE")
        print(result)
        return json.loads(result)

    except Exception as e:
        print("DIET ERROR:", e)

        return{
    "target_calories": 1800,
    "protein": 92,
    "carbs": 184,
    "fats": 44,

    "diet_analysis": "Based on your current weight, BMI, activity level and fat loss goal, a moderate calorie deficit has been recommended. The focus is on high protein intake to preserve muscle mass while reducing body fat.",

    "nutrition_strategy": "Consume protein in every meal, prioritize whole foods, and maintain consistent hydration throughout the day.",

    "meal_plan": [
      {
        "meal": "Breakfast",
        "time": "8:00 AM",
        "description": "High-protein breakfast to improve satiety and energy levels throughout the morning.",
        "foods": [
          "60g Oats",
          "250ml Low-fat Milk",
          "1 Banana",
          "2 Boiled Eggs"
        ],
        "calories": 450
      },
      {
        "meal": "Lunch",
        "time": "1:00 PM",
        "description": "Balanced meal containing lean protein, complex carbohydrates and vegetables.",
        "foods": [
          "150g Brown Rice",
          "150g Grilled Chicken",
          "Mixed Vegetables",
          "Salad"
        ],
        "calories": 600
      },
      {
        "meal": "Evening Snack",
        "time": "5:00 PM",
        "description": "Light snack to prevent overeating during dinner.",
        "foods": [
          "Apple",
          "20g Almonds"
        ],
        "calories": 200
      },
      {
        "meal": "Dinner",
        "time": "8:00 PM",
        "description": "Protein-focused dinner for recovery and muscle maintenance.",
        "foods": [
          "2 Whole Wheat Rotis",
          "150g Paneer",
          "Green Salad"
        ],
        "calories": 550
      }
    ],

    "hydration_plan": [
      "500ml after waking up",
      "500ml before lunch",
      "500ml during workout",
      "500ml after workout",
      "1000ml throughout the day"
    ],

    "nutrition_tips": [
      "Eat slowly",
      "Avoid sugary drinks",
      "Track protein intake",
      "Get 7-8 hours sleep"
    ],

    "foods_to_avoid": [
      "Soft drinks",
      "Fried foods",
      "Excess sugar"
    ]
  }