import cv2
import mediapipe as mp
from .angle_utils import is_lunge_visible, calculate_angle

mp_pose = mp.solutions.pose
mp_draw = mp.solutions.drawing_utils
pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)

def process_lunge(source):
    cap = cv2.VideoCapture(source)
    counter = 0
    stage = None
    min_angle = 180
    rep_min_angle = 180
    good_reps = 0
    bad_reps = 0
    rep_depths = []
    selected_side = None
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb)
        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            if is_lunge_visible(landmarks, mp_pose):
                left_vis = (
                    landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].visibility +
                    landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].visibility +
                    landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].visibility
                )
                right_vis = (
                    landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].visibility +
                    landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].visibility +
                    landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].visibility
                )
                if selected_side is None:
                    if left_vis > right_vis:
                        selected_side = "LEFT"
                    else:
                        selected_side = "RIGHT"
                if selected_side == "LEFT":
                    hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP.value]
                    knee = landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value]
                    ankle = landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value]
                else:
                    hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value]
                    knee = landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value]
                    ankle = landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value]
                hip_coords = [hip.x, hip.y]
                knee_coords = [knee.x, knee.y]
                ankle_coords = [ankle.x, ankle.y]
                angle = calculate_angle(hip_coords, knee_coords, ankle_coords)
                if angle < min_angle:
                    min_angle = angle
                if angle < rep_min_angle:
                    rep_min_angle = angle
                if stage is None:
                    stage = "up" if angle > 140 else "down"
                if angle < 90 and stage == "up":
                    stage = "down"
                elif angle > 150 and stage == "down":
                    counter += 1
                    stage = "up"
                    rep_depths.append(rep_min_angle)
                    if rep_min_angle < 90:
                        good_reps += 1
                    else:
                        bad_reps += 1
                    print(f"Rep {counter} | Depth: {rep_min_angle:.1f}")
                    rep_min_angle = 180
                mp_draw.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
                cv2.putText(frame, f"Reps: {counter}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(frame, f"Stage: {stage}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                cv2.putText(frame, f"Angle: {int(angle)}", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
                cv2.putText(frame, f"Good Reps: {good_reps}", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.putText(frame, f"Bad Reps: {bad_reps}", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            else:
                cv2.putText(frame, "Full Body Not Visible", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        cv2.imshow("Squat Analysis", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break
    cap.release()
    cv2.destroyAllWindows()
    if len(rep_depths) > 0:
        average_depth = sum(rep_depths) / len(rep_depths)
    else:
        average_depth = min_angle
    if average_depth < 70:
        score = 10
        feedback = "Excellent Depth"
    elif average_depth < 90:
        score = 8
        feedback = "Good Depth"
    elif average_depth < 110:
        score = 6
        feedback = "Go Lower"
    else:
        score = 4
        feedback = "Poor Depth"
    result = {
        "exercise": "lunge",
        "reps": counter,
        "good_reps": good_reps,
        "bad_reps": bad_reps,
        "average_depth": float(round(average_depth, 2)),
        "score": score,
        "feedback": feedback
    }

    return result
