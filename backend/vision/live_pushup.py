import cv2
import mediapipe as mp
from vision.angle_utils import calculate_angle

mp_pose = mp.solutions.pose

pose = mp_pose.Pose(
    static_image_mode=False,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

counter = 0
stage = "up"

def process_frame(frame):

    global counter, stage

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = pose.process(rgb)

    if not results.pose_landmarks:
        return {
            "reps": counter,
            "stage": stage
        }

    landmarks = results.pose_landmarks.landmark

    shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
    elbow = landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value]
    wrist = landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value]

    angle = calculate_angle(
        [shoulder.x, shoulder.y],
        [elbow.x, elbow.y],
        [wrist.x, wrist.y]
    )

    if angle < 120 and stage == "up":
        stage = "down"

    elif angle > 140 and stage == "down":
        counter += 1
        stage = "up"

    return {
        "reps": counter,
        "stage": stage,
        "angle": round(angle, 2)
    }