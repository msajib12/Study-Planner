import streamlit as st
import pandas as pd
import hashlib
import yagmail
from datetime import datetime
from PIL import Image
import os

# ---------------- CONFIG ---------------- #
st.set_page_config(page_title="Study Planner Ultimate", layout="wide")

# ---------------- FILE PATHS ---------------- #
USER_FILE = "users.xlsx"
DATA_FILE = "study_data.xlsx"
IMG_FOLDER = "profiles"

os.makedirs(IMG_FOLDER, exist_ok=True)

# ---------------- INIT FILES ---------------- #
if not os.path.exists(USER_FILE):
    pd.DataFrame(columns=[
        "email","password","name","class","university","goal","image"
    ]).to_excel(USER_FILE, index=False)

if not os.path.exists(DATA_FILE):
    pd.DataFrame(columns=[
        "email","date","subject","hours"
    ]).to_excel(DATA_FILE, index=False)

# ---------------- UTILS ---------------- #
def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

def send_email(user_email):
    try:
        yag = yagmail.SMTP("your_email@gmail.com", "your_app_password")
        yag.send(
            "lap.sajib.2k23@gmail.com",
            "New User Registered",
            f"{user_email} has created an account."
        )
    except Exception as e:
        print("Email error:", e)

# ---------------- THEME ---------------- #
theme = st.sidebar.selectbox("🎨 Theme", ["Light", "Dark"])

if theme == "Dark":
    st.markdown("""
    <style>
    body {background-color:#0e1117;color:white;}
    .stApp {background-color:#0e1117;}
    </style>
    """, unsafe_allow_html=True)

# ---------------- SESSION ---------------- #
if "user" not in st.session_state:
    st.session_state.user = None

st.title("📚 Study Planner Ultimate")

# ---------------- LOAD DATA ---------------- #
users_df = pd.read_excel(USER_FILE)
data_df = pd.read_excel(DATA_FILE)

# ---------------- AUTH ---------------- #
if not st.session_state.user:

    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])

    # -------- LOGIN -------- #
    with tab1:
        email = st.text_input("Gmail")
        pwd = st.text_input("Password", type="password")

        if st.button("Login"):
            user = users_df[
                (users_df["email"] == email) &
                (users_df["password"] == hash_password(pwd))
            ]

            if not user.empty:
                st.session_state.user = email
                st.success("Login successful ✅")
                st.rerun()
            else:
                st.error("Invalid credentials ❌")

    # -------- REGISTER -------- #
    with tab2:
        email = st.text_input("Gmail (must be @gmail.com)")
        pwd = st.text_input("Create Password", type="password")

        if st.button("Register"):
            if "@gmail.com" not in email:
                st.error("Use a valid Gmail ❌")
            elif email in users_df["email"].values:
                st.error("User already exists ❌")
            else:
                new_user = pd.DataFrame([[
                    email,
                    hash_password(pwd),
                    "", "", "", 2.0, ""
                ]], columns=users_df.columns)

                users_df = pd.concat([users_df, new_user])
                users_df.to_excel(USER_FILE, index=False)

                send_email(email)

                st.success("Account created successfully 🎉")

# ---------------- MAIN APP ---------------- #
else:
    email = st.session_state.user

    user_row = users_df[users_df["email"] == email].iloc[0]

    st.sidebar.title("👤 Profile Settings")

    name = st.sidebar.text_input("Name", user_row["name"])
    class_name = st.sidebar.text_input("Class", user_row["class"])
    uni = st.sidebar.text_input("University", user_row["university"])
    goal = st.sidebar.number_input("Daily Goal (hrs)", value=float(user_row["goal"]))

    uploaded_img = st.sidebar.file_uploader("Upload Profile Picture", type=["png","jpg","jpeg"])

    img_path = user_row["image"]

    if uploaded_img:
        img_path = f"{IMG_FOLDER}/{email}.png"
        with open(img_path, "wb") as f:
            f.write(uploaded_img.getbuffer())

    if st.sidebar.button("💾 Save Profile"):
        users_df.loc[users_df["email"] == email,
                     ["name","class","university","goal","image"]] = \
            [name, class_name, uni, goal, img_path]

        users_df.to_excel(USER_FILE, index=False)
        st.sidebar.success("Profile Saved ✅")

    if img_path and os.path.exists(img_path):
        st.sidebar.image(img_path, width=120)

    st.sidebar.markdown(f"🔗 Your User ID: `{email}`")

    if st.sidebar.button("🚪 Logout"):
        st.session_state.user = None
        st.rerun()

    # ---------------- DASHBOARD ---------------- #
    st.subheader("📊 Dashboard")

    user_data = data_df[data_df["email"] == email]

    today = datetime.now().strftime("%Y-%m-%d")
    today_df = user_data[user_data["date"] == today]

    total_today = today_df["hours"].sum() if not today_df.empty else 0

    col1, col2 = st.columns(2)
    col1.metric("Today's Study", f"{total_today} / {goal} hrs")
    col2.metric("Total Sessions", len(user_data))

    # ---------------- ADD STUDY ---------------- #
    st.markdown("### ➕ Add Study Session")

    date = st.date_input("Date")
    subject = st.text_input("Subject")
    hours = st.number_input("Hours", min_value=0.0)

    if st.button("Add Study"):
        new_row = pd.DataFrame([[
            email, str(date), subject, hours
        ]], columns=data_df.columns)

        data_df = pd.concat([data_df, new_row])
        data_df.to_excel(DATA_FILE, index=False)

        st.success("Study session added ✅")
        st.rerun()

    # ---------------- CHART ---------------- #
    st.markdown("### 📈 Study Progress")

    if not user_data.empty:
        chart_data = user_data.groupby("date")["hours"].sum()
        st.line_chart(chart_data)

    # ---------------- HISTORY ---------------- #
    st.markdown("### 📋 Study History")
    st.dataframe(user_data.sort_values(by="date", ascending=False))

    # ---------------- FEEDBACK ---------------- #
    if total_today < goal:
        st.warning("⚠️ You haven't reached your goal today!")
    else:
        st.success("🔥 Goal achieved! Great job!")