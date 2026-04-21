import cv2
import mediapipe as mp
import numpy as np
import time
import pyttsx3

# ================= INIT =================
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

engine = pyttsx3.init()
engine.setProperty('rate', 170)


def speak(text):
    try:
        engine.say(text)
        engine.runAndWait()
    except:
        pass


# ================= ANGLE =================
def calculate_angle(a, b, c):
    a, b, c = np.array(a), np.array(b), np.array(c)

    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - \
              np.arctan2(a[1]-b[1], a[0]-b[0])

    angle = abs(radians * 180.0 / np.pi)
    return 360 - angle if angle > 180 else angle


# ================= CAMERA =================
def init_camera():
    cap = cv2.VideoCapture(0, cv2.CAP_MSMF)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)

    for _ in range(10):
        cap.read()

    return cap


def get_frame(cap):
    cap.grab()
    ret, frame = cap.retrieve()
    if not ret:
        return None
    return frame


# ================= REST =================
def rest_timer(cap, seconds, text="REST"):
    speak(text)

    start = time.time()

    while True:
        frame = get_frame(cap)
        if frame is None:
            continue

        remaining = int(seconds - (time.time() - start))

        # NO BLACK SCREEN — ONLY TEXT
        cv2.putText(frame, text, (220, 200),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,255,255), 3)

        cv2.putText(frame, f"{remaining}s", (260, 300),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (0,255,0), 4)

        cv2.putText(frame, "Press S to skip", (200, 400),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

        cv2.imshow("AI Fitness Coach", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('s'):
            speak("Rest skipped")
            break

        if key == ord('q') or remaining <= 0:
            break


# ================= MOTIVATION =================
def should_motivate(counter):
    return counter > 0 and counter % 5 == 0


# ================= MAIN WORKOUT =================
def run_workout_session(session):

    cap = init_camera()

    score = 0
    completed = True
    details = []

    with mp_pose.Pose(min_detection_confidence=0.6,
                      min_tracking_confidence=0.6) as pose:

        for i, ex in enumerate(session):

            name = ex["name"]
            sets = ex["sets"]
            target = ex["reps"]

            speak(f"Starting {name}")

            for s in range(sets):

                counter = 0
                stage = "down"
                good_reps = 0

                feedback = ""
                bad_form = 0
                last_feedback = 0

                while counter < target:

                    frame = get_frame(cap)
                    if frame is None:
                        continue

                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    res = pose.process(rgb)
                    frame = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

                    try:
                        lm = res.pose_landmarks.landmark
                        good_rep = True

                        # ========== BICEP CURL ==========
                        if name == "Bicep Curl":
                            angle = calculate_angle(
                                [lm[11].x, lm[11].y],
                                [lm[13].x, lm[13].y],
                                [lm[15].x, lm[15].y])

                            if angle > 160:
                                stage = "down"

                            if angle < 40 and stage == "down":
                                stage = "up"
                                counter += 1
                                speak(str(counter))

                                if angle < 30:
                                    score += 15
                                    good_reps += 1
                                else:
                                    score += 8
                                    good_rep = False

                        # ========== PUSH UP ==========
                        elif name == "Push Up":
                            angle = calculate_angle(
                                [lm[11].x, lm[11].y],
                                [lm[13].x, lm[13].y],
                                [lm[15].x, lm[15].y])

                            if angle < 90:
                                stage = "down"

                            if angle > 160 and stage == "down":
                                stage = "up"
                                counter += 1
                                speak(str(counter))

                                if angle < 70:
                                    score += 15
                                    good_reps += 1
                                else:
                                    score += 8
                                    good_rep = False

                        # ========== SQUAT ==========
                        elif name == "Squat":
                            angle = calculate_angle(
                                [lm[23].x, lm[23].y],
                                [lm[25].x, lm[25].y],
                                [lm[27].x, lm[27].y])

                            if angle < 90:
                                stage = "down"

                            if angle > 160 and stage == "down":
                                stage = "up"
                                counter += 1
                                speak(str(counter))

                                if angle < 80:
                                    score += 15
                                    good_reps += 1
                                else:
                                    score += 8
                                    good_rep = False

                        # ========== SHOULDER PRESS ==========
                        elif name == "Shoulder Press":
                            if lm[13].y > lm[11].y:
                                stage = "down"

                            if lm[13].y < lm[11].y - 0.05 and stage == "down":
                                stage = "up"
                                counter += 1
                                speak(str(counter))
                                score += 10
                                good_reps += 1

                        # ========== FEEDBACK ==========
                        if not good_rep:
                            bad_form += 1
                        else:
                            bad_form = 0

                        if bad_form >= 2 and (counter - last_feedback >= 3):

                            if name == "Squat":
                                feedback = "Go deeper"
                            elif name == "Push Up":
                                feedback = "Lower body"
                            elif name == "Bicep Curl":
                                feedback = "Lift higher"

                            speak(feedback)
                            last_feedback = counter
                            bad_form = 0

                        # motivation
                        if should_motivate(counter):
                            speak("Keep going")

                    except:
                        pass

                    # ========== SKIP SET (S = SINGLE PRESS) ==========
                    key = cv2.waitKey(1) & 0xFF

                    if key == ord('q'):
                        completed = False
                        break

                    if key == ord('s'):
                        speak("Skipping set")
                        counter = target
                        break

                    # ========== CLEAN CAMERA UI (NO BLACK BACKGROUND) ==========
                    cv2.putText(frame, f"Exercise: {name}", (20, 40),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

                    cv2.putText(frame, f"Set {s+1}/{sets}", (20, 75),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

                    cv2.putText(frame, f"Reps {counter}/{target}", (20, 110),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,255), 2)

                    cv2.putText(frame, f"Score {score}", (20, 145),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,0), 2)

                    cv2.putText(frame, f"Feedback: {feedback}", (20, 180),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,200,255), 2)

                    if res.pose_landmarks:
                        mp_drawing.draw_landmarks(
                            frame, res.pose_landmarks, mp_pose.POSE_CONNECTIONS)

                    cv2.imshow("AI Fitness Coach", frame)

                perf = good_reps / target if target else 0

                details.append({
                    "exercise": name,
                    "set": s + 1,
                    "done": counter,
                    "target": target,
                    "performance": perf
                })

                if s < sets - 1:
                    rest_timer(cap, 30, "Rest")

            if i < len(session) - 1:
                rest_timer(cap, 30, "Next Exercise")

    cap.release()
    cv2.destroyAllWindows()

    return {
        "score": score,
        "completed": completed,
        "details": details
    }