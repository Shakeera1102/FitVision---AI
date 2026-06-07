from pydantic import BaseModel

class WorkoutDay(BaseModel):
    day: str
    focus: str


class WorkoutResponse(BaseModel):
    bmi: float
    calories: int
    timeline: str
    workout_plan: list[WorkoutDay]