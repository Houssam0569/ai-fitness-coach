from memory import load_user, save_user, update_level
from program_engine import build_workout_session
from camera_tracking import run_workout_session
from analytics import plot_progress
from datetime import datetime
import time


print("🤖 AI FITNESS COACH")

# =========================
# USER LOGIN
# =========================
username = input("Enter your name: ").lower()
user = load_user(username)

# =========================
# NEW USER SETUP
# =========================
if not user:
    print("\n👤 New user detected")

    user = {
        "level": input("Level (beginner/intermediate/advanced): "),
        "goal": input("Goal (weight_loss/strength): "),
        "injury": input("Injury (none/knee/shoulder/etc): "),
        "days": int(input("Training days per week: ")),
        "age": int(input("Age: ")),
        "history": []
    }

    save_user(username, user)

else:
    print(f"\n👋 Welcome back {username}")


# =========================
# GENERATE WORKOUT
# =========================
session = build_workout_session()

print("\n🏋️ Starting workout session...\n")


# =========================
# RUN CAMERA TRACKING
# =========================
result = run_workout_session(session)

score = result["score"]
completed = result["completed"]
details = result["details"]

print(f"\n📊 Score: {score}")


# =========================
# COMPLETION CHECK
# =========================
if completed:
    print("✅ Workout fully completed!")
else:
    print("⚠️ Workout NOT completed")


# =========================
# SHOW MISSED REPS
# =========================
for d in details:
    if d["done"] < d["target"]:
        print(f"❌ {d['exercise']} Set {d['set']} incomplete ({d['done']}/{d['target']})")


# =========================
# SAVE HISTORY
# =========================
user["history"].append({
    "score": score,
    "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
    "completed": completed
})


# =========================
# LEVEL UPDATE (ONLY IF COMPLETED)
# =========================
if completed:
    new_level, status = update_level(score, user["level"])
    user["level"] = new_level
else:
    status = "stay"


save_user(username, user)


# =========================
# FEEDBACK LEVEL
# =========================
if status == "upgrade":
    print("🔥 Level up!")
elif status == "downgrade":
    print("⚠️ Level decreased")
else:
    print("👍 Keep going")


# =========================
# GRAPH PROGRESS
# =========================
print("\n📊 Generating progress graph...")
plot_progress(user["history"])


# =========================
# END SESSION COUNTDOWN
# =========================
print("\n⏳ Ending session...")
for i in range(5, 0, -1):
    print(i)
    time.sleep(1)

print("✅ Done")