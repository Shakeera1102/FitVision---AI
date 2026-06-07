from fastapi import FastAPI

from routes.workout import router as workout_router
from routes.vision import router as vision_router
from routes.dashboard import router as dashboard_router
from routes.diet import router as diet_router
from routes.coach import router as coach_router

app = FastAPI(
    title="FitVision AI"
)

from fastapi.middleware.cors import CORSMiddleware

# CORS FIX
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    workout_router,
    prefix="/api/workout",
    tags=["Workout"]
)

app.include_router(
    vision_router,
    prefix="/api/vision",
    tags=["Vision"]
)

app.include_router(
    dashboard_router,
    prefix="/api/dashboard",
    tags=["Dashboard"]
)

app.include_router(
    diet_router,
    prefix="/api/diet",
    tags=["Diet"]
)


app.include_router(
    coach_router,
    prefix="/api/coach",
    tags=["Coach"]
)