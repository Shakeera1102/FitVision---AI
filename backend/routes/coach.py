from fastapi import APIRouter
from pydantic import BaseModel
from services.coach_service import ask_gemini
from database.mongodb import db

router = APIRouter()

class CoachRequest(BaseModel):
    question: str
    profile: dict | None = None

@router.post("/ask")
def ask_coach(data: CoachRequest):

    answer = ask_gemini(data.question)

    return {
        "answer": answer
    }


@router.get("/history")
def get_history():

    chats = list(
        db.coach_history.find(
            {},
            {"_id": 0}
        ).sort("timestamp", -1)
    )

    return chats