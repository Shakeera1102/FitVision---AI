from pydantic import BaseModel

class VisionRequest(BaseModel):
    exercise: str
    video_path: str