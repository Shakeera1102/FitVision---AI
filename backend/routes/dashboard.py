from fastapi import APIRouter

router = APIRouter()

@router.get("/health-score")
async def health_score():

    return {
        "score": 82,
        "grade": "Excellent"
    }