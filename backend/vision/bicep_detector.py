import cv2
import mediapipe as mp
from vision.angle_utils import calculate_angle, is_bicep_curl_visible

mp_pose = mp.solutions.pose
mp_draw = mp.solutions.drawing_utils
pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)

def process_bicep(source):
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
            if is_bicep_curl_visible(landmarks, mp_pose):
                left_vis = (
                    landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].visibility +
                    landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].visibility +
                    landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].visibility
                )
                right_vis = (
                    landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].visibility +
                    landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].visibility +
                    landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].visibility
                )
                if selected_side is None:
                    if left_vis > right_vis:
                        selected_side = "LEFT"
                    else:
                        selected_side = "RIGHT"
                if selected_side == "LEFT":
                    shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
                    elbow = landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value]
                    wrist = landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value]
                else:
                    shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
                    elbow = landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value]
                    wrist = landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value]
                shoulder_coords = [shoulder.x, shoulder.y]
                elbow_coords = [elbow.x, elbow.y]
                wrist_coords = [wrist.x, wrist.y]
                angle = calculate_angle(shoulder_coords, elbow_coords, wrist_coords)
                if angle < min_angle:
                    min_angle = angle
                if angle < rep_min_angle:
                    rep_min_angle = angle
                if stage is None:
                    stage = "down" if angle > 130 else "up"
                if angle < 90 and stage == "down":
                    counter += 1
                    stage = "up"
                    rep_depths.append(rep_min_angle)
                    if rep_min_angle < 70:
                        good_reps += 1
                    else:
                        bad_reps += 1
                    print(f"Rep {counter} | Curl Angle: {rep_min_angle:.1f}")
                    rep_min_angle = 180
                elif angle > 130:
                    stage = "down"
                mp_draw.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
                cv2.putText(frame, f"Curls: {counter}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(frame, f"Stage: {stage}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                cv2.putText(frame, f"Angle: {int(angle)}", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
                cv2.putText(frame, f"Good: {good_reps}", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.putText(frame, f"Bad: {bad_reps}", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            else:
                cv2.putText(frame, "Arm Not Visible", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        cv2.imshow("Bicep Curl Analysis", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break
    cap.release()
    cv2.destroyAllWindows()
    if len(rep_depths) > 0:
        average_depth = float(round(sum(rep_depths) / len(rep_depths), 2))
    else:
        average_depth = float(round(min_angle, 2))
    if average_depth < 60:
        score = 10
        feedback = "Excellent Curl Range"
    elif average_depth < 80:
        score = 8
        feedback = "Good Curl Range"
    elif average_depth < 100:
        score = 6
        feedback = "Curl Higher"
    else:
        score = 4
        feedback = "Poor Curl Range"
    result = {
        "exercise": "bicep_curl",
        "reps": counter,
        "good_reps": good_reps,
        "bad_reps": bad_reps,
        "average_depth": average_depth,
        "score": score,
        "feedback": feedback
    }
    return result
