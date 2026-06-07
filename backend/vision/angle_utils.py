import numpy as np

def calculate_angle(a, b, c):

    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = np.arctan2(
        c[1] - b[1],
        c[0] - b[0]
    ) - np.arctan2(
        a[1] - b[1],
        a[0] - b[0]
    )

    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180:
        angle = 360 - angle

    return angle


def is_pushup_visible(landmarks, mp_pose):

    left_visible = (
        landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].visibility > 0.5 and
        landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].visibility > 0.5 and
        landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].visibility > 0.5
    )

    right_visible = (
        landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].visibility > 0.5 and
        landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].visibility > 0.5 and
        landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].visibility > 0.5
    )

    return left_visible or right_visible


def is_bicep_curl_visible(landmarks, mp_pose):

    points = [
        mp_pose.PoseLandmark.LEFT_SHOULDER,
        mp_pose.PoseLandmark.LEFT_ELBOW,
        mp_pose.PoseLandmark.LEFT_WRIST,
        mp_pose.PoseLandmark.RIGHT_SHOULDER,
        mp_pose.PoseLandmark.RIGHT_ELBOW,
        mp_pose.PoseLandmark.RIGHT_WRIST,
    ]

    for point in points:
        if landmarks[point.value].visibility < 0.5:
            return False

    return True
def is_lunge_visible(landmarks, mp_pose):

    points = [
        mp_pose.PoseLandmark.LEFT_HIP,
        mp_pose.PoseLandmark.LEFT_KNEE,
        mp_pose.PoseLandmark.LEFT_ANKLE,
        mp_pose.PoseLandmark.RIGHT_HIP,
        mp_pose.PoseLandmark.RIGHT_KNEE,
        mp_pose.PoseLandmark.RIGHT_ANKLE,
    ]

    for point in points:
        if landmarks[point.value].visibility < 0.5:
            return False

    return True

def is_body_visible(landmarks, mp_pose):

    points = [
        mp_pose.PoseLandmark.LEFT_HIP,
        mp_pose.PoseLandmark.LEFT_KNEE,
        mp_pose.PoseLandmark.LEFT_ANKLE,
        mp_pose.PoseLandmark.RIGHT_HIP,
        mp_pose.PoseLandmark.RIGHT_KNEE,
        mp_pose.PoseLandmark.RIGHT_ANKLE,
    ]

    for point in points:
        if landmarks[point.value].visibility < 0.5:
            return False

    return True