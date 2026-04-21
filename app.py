import streamlit as st
import pandas as pd
from datetime import datetime

from memory import load_user, save_user, update_level
from program_engine import build_workout_session
from camera_tracking import run_workout_session

# =========================
# CONFIG
# =========================
st.set_page_config(page_title="AI Fitness Coach", layout="wide")

st.title("AI Fitness Coach")

# =========================
# LOGIN
# =========================
username = st.text_input("Username")

if not username:
    st.stop()

user = load_user(username)

# =========================
# NEW USER SETUP
# =========================
if not user:
    st.subheader("Create Profile")

    level = st.selectbox("Level", ["beginner", "intermediate", "advanced"])
    goal = st.selectbox("Goal", ["weight_loss", "strength"])
    injury = st.text_input("Injury")
    days = st.slider("Training days per week", 1, 7, 3)
    age = st.number_input("Age", 10, 80, 20)

    if st.button("Create"):
        user = {
            "level": level,
            "goal": goal,
            "injury": injury,
            "days": days,
            "age": age,
            "history": []
        }
        save_user(username, user)
        st.success("User created")
        st.stop()

# =========================
# TABS
# =========================
tab1, tab2, tab3, tab4 = st.tabs(
    ["Profile", "Workout", "Analytics", "History"]
)

# =========================
# PROFILE TAB
# =========================
with tab1:
    st.subheader("User Profile")

    col1, col2 = st.columns(2)

    with col1:
        st.write("Level:", user["level"])
        st.write("Goal:", user["goal"])
        st.write("Injury:", user["injury"])

    with col2:
        st.write("Training days:", user["days"])
        st.write("Age:", user["age"])

# =========================
# WORKOUT TAB
# =========================
with tab2:
    st.subheader("Workout Plan")

    session = build_workout_session()

    st.json(session)

    if st.button("Start Workout Session"):
        st.warning("Camera will start")

        result = run_workout_session(session)

        score = result["score"]
        completed = result["completed"]

        st.success(f"Score: {score}")

        # SAVE SESSION
        session_data = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "score": score,
            "completed": completed
        }

        user["history"].append(session_data)

        # UPDATE LEVEL
        if completed:
            new_level, status = update_level(score, user["level"])
            user["level"] = new_level
        else:
            status = "stay"

        save_user(username, user)

        st.write("Level status:", status)

# =========================
# ANALYTICS TAB
# =========================
with tab3:
    st.subheader("Performance Analytics")

    if not user["history"]:
        st.write("No data yet")
    else:
        df = pd.DataFrame(user["history"])

        col1, col2 = st.columns(2)

        with col1:
            st.write("Score progression")
            st.line_chart(df["score"])

        with col2:
            st.write("Completion rate")
            completion_rate = df["completed"].mean()
            st.metric("Completion", f"{completion_rate*100:.1f}%")

        # =========================
        # AI RECOMMENDATIONS
        # =========================
        st.subheader("Recommendations")

        avg_score = df["score"].mean()

        if avg_score > 180:
            st.write("Increase intensity or volume")
        elif avg_score < 100:
            st.write("Reduce intensity and focus on form")
        else:
            st.write("Maintain current program")

# =========================
# HISTORY TAB
# =========================
with tab4:
    st.subheader("Workout History")

    if not user["history"]:
        st.write("No history available")
    else:
        df = pd.DataFrame(user["history"])
        st.dataframe(df)