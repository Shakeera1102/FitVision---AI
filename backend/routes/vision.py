from fastapi import APIRouter

from fastapi import APIRouter, UploadFile, File, Form
from services.vision_service import analyze_exercise
from database.mongodb import db
import os
import base64
import numpy as np
import cv2
from fastapi import Body
from vision.live_pushup import process_frame

router = APIRouter()

@router.get("/mongo-test")
def mongo_test():

    try:
        result = db.exercise_sessions.insert_one({
            "test": "hello"
        })

        return {
            "status": "success",
            "id": str(result.inserted_id)
        }

    except Exception as e:
        return {
            "status": "failed",
            "error": str(e)
        }

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/analyze")
async def analyze(
    exercise: str = Form(...),
    video: UploadFile = File(...)
):

    try:
        # Save uploaded video
        file_path = os.path.join(
            UPLOAD_DIR,
            video.filename
        )

        with open(file_path, "wb") as buffer:
            buffer.write(await video.read())

        # Analyze video
        result = analyze_exercise(
            exercise,
            file_path
        )

        # Save result to MongoDB
        db.exercise_sessions.insert_one({
            "exercise": result["exercise"],
            "reps": result["reps"],
            "good_reps": result["good_reps"],
            "bad_reps": result["bad_reps"],
            "average_depth": result["average_depth"],
            "score": result["score"],
            "feedback": result["feedback"]
        })

        return {
            "status": "saved",
            "result": result
        }

    except Exception as e:
        print("VISION ERROR:")
        print(e)

        return {
            "status": "failed",
            "error": str(e)
        }

@router.post("/live-frame")
async def live_frame(data: dict = Body(...)):

    image_data = data["image"]

    image_data = image_data.split(",")[1]

    img_bytes = base64.b64decode(image_data)

    np_arr = np.frombuffer(
        img_bytes,
        np.uint8
    )

    frame = cv2.imdecode(
        np_arr,
        cv2.IMREAD_COLOR
    )

    result = process_frame(frame)

    return result