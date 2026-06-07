import cv2
import mediapipe as mp
from vision.angle_utils import calculate_angle, is_pushup_visible

mp_pose = mp.solutions.pose
mp_draw = mp.solutions.drawing_utils

pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)

def process_pushup(source):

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

            if is_pushup_visible(landmarks, mp_pose):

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

                print("ANGLE:", round(angle, 2))

                if angle < min_angle:
                    min_angle = angle

                if angle < rep_min_angle:
                    rep_min_angle = angle

                if stage is None:
                    stage = "up" if angle > 150 else "down"

                if angle < 120 and stage == "up":
                    stage = "down"

                elif angle > 140 and stage == "down":

                    counter += 1
                    stage = "up"

                    rep_depths.append(rep_min_angle)

                    if rep_min_angle < 120:
                        good_reps += 1
                    else:
                        bad_reps += 1

                    print(f"Rep {counter} | Depth: {rep_min_angle:.1f}")

                    rep_min_angle = 180

                mp_draw.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

                cv2.putText(frame, f"Pushups: {counter}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(frame, f"Stage: {stage}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                cv2.putText(frame, f"Angle: {int(angle)}", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
                cv2.putText(frame, f"Good: {good_reps}", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.putText(frame, f"Bad: {bad_reps}", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

            else:
                cv2.putText(frame, "Full Body Not Visible", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        cv2.imshow("Pushup Analysis", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

    if len(rep_depths) > 0:
        average_depth = float(round(sum(rep_depths) / len(rep_depths), 2))
    else:
        average_depth = float(round(min_angle, 2))

    if average_depth < 70:
        score = 10
        feedback = "Excellent Pushup Depth"
    elif average_depth < 90:
        score = 8
        feedback = "Good Pushup Depth"
    elif average_depth < 110:
        score = 6
        feedback = "Go Lower"
    else:
        score = 4
        feedback = "Poor Pushup Form"

    result = {
        "exercise": "pushup",
        "reps": counter,
        "good_reps": good_reps,
        "bad_reps": bad_reps,
        "average_depth": average_depth,
        "score": score,
        "feedback": feedback
    }
    return result
