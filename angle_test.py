import cv2
import mediapipe as mp
import numpy as np

# =============================
# ANGLE FUNCTION
# =============================
def calculate_angle(a, b, c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - \
              np.arctan2(a[1] - b[1], a[0] - b[0])

    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180:
        angle = 360 - angle

    return angle


# =============================
# SCORE FUNCTION
# =============================
def quality_score(angle, down_th, up_th):
    if angle > down_th:
        return 1
    elif angle < up_th:
        return 1
    return 0


# =============================
# MODE SELECTION
# =============================
print("Select Mode:")
print("1 - Bicep Curl")
print("2 - Shoulder Press")

mode = input("Enter choice: ")

# =============================
# MEDIA PIPE
# =============================
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0, cv2.CAP_MSMF)

# =============================
# COUNTERS
# =============================
bicep_left = 0
bicep_right = 0

sp_left = 0
sp_right = 0

# =============================
# STATES
# =============================
l_b_down = False
r_b_down = False

l_sp_down = False
r_sp_down = False

# =============================
# SCORE
# =============================
score_history = []
score = 0

# =============================
# MAIN LOOP
# =============================
with mp_pose.Pose() as pose:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False

        results = pose.process(image)

        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        try:
            lm = results.pose_landmarks.landmark

            # ================= LEFT =================
            ls = [lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                  lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]

            le = [lm[mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                  lm[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]

            lw = [lm[mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                  lm[mp_pose.PoseLandmark.LEFT_WRIST.value].y]

            l_angle = calculate_angle(ls, le, lw)

            # ================= RIGHT =================
            rs = [lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                  lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]

            re = [lm[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x,
                  lm[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y]

            rw = [lm[mp_pose.PoseLandmark.RIGHT_WRIST.value].x,
                  lm[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]

            r_angle = calculate_angle(rs, re, rw)

            # ================= BICEP CURL =================
            if mode == "1":

                # LEFT
                if l_angle > 160:
                    l_b_down = True

                if l_angle < 60 and l_b_down:
                    bicep_left += 1
                    l_b_down = False

                # RIGHT
                if r_angle > 160:
                    r_b_down = True

                if r_angle < 60 and r_b_down:
                    bicep_right += 1
                    r_b_down = False

                # SCORE
                s = (
                    quality_score(l_angle, 160, 60) +
                    quality_score(r_angle, 160, 60)
                ) * 50

            # ================= SHOULDER PRESS =================
            if mode == "2":

                # LEFT
                if l_angle > 160:
                    l_sp_down = True

                if l_angle < 120 and l_sp_down:
                    sp_left += 1
                    l_sp_down = False

                # RIGHT
                if r_angle > 160:
                    r_sp_down = True

                if r_angle < 120 and r_sp_down:
                    sp_right += 1
                    r_sp_down = False

                # SCORE
                s = (
                    quality_score(l_angle, 160, 120) +
                    quality_score(r_angle, 160, 120)
                ) * 50

            # ================= SCORE SMOOTHING =================
            score_history.append(s)

            if len(score_history) > 30:
                score_history.pop(0)

            score = sum(score_history) / len(score_history)

        except:
            pass

        # ================= DRAW =================
        mp_drawing.draw_landmarks(
            image,
            results.pose_landmarks,
            mp_pose.POSE_CONNECTIONS
        )

        # ================= UI =================
        if mode == "1":
            cv2.putText(image, f'Bicep L: {bicep_left}', (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.putText(image, f'Bicep R: {bicep_right}', (30, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        if mode == "2":
            cv2.putText(image, f'Shoulder L: {sp_left}', (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            cv2.putText(image, f'Shoulder R: {sp_right}', (30, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        # SCORE DISPLAY
        cv2.putText(image, f'Score: {int(score)} / 100',
                    (30, 150),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255, 0, 255),
                    2)

        cv2.imshow("AI Fitness Coach", image)

        if cv2.waitKey(10) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()