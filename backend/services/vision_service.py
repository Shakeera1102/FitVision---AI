from vision.pushup_detector import process_pushup
from vision.bicep_detector import process_bicep
from vision.lunge_detector import process_lunge
from vision.squat_detector import process_squat

def analyze_exercise(exercise, video_path):

    if exercise == "pushup":
        return process_pushup(video_path)

    elif exercise == "bicep_curl":
        return process_bicep(video_path)
    
    elif exercise == "lunge":
        return process_lunge(video_path)
    
    elif exercise == "squat":
        return process_squat(video_path)

    return {
        "error": "Unsupported exercise"
    }