# app/main.py
"""
UI Upgrades:
- Left navigation menu
- Ask-your-data chat integrated into AI Insights tab
- Buttons for Add/Remove employees moved to top
- Forecast range selector moved to top
- Better chat UI (chat bubbles)
- Dark theme applied
"""

import sys
from pathlib import Path
import textwrap
import datetime as dt
import streamlit as st
import pandas as pd
import json
import plotly.express as px
from streamlit_option_menu import option_menu

# Ensure project root is in sys.path
project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from app.utils.llm_insights import LLMInsightEngine

import os
from dotenv import load_dotenv

# load .env if present
load_dotenv()

# Get Google API Key from environment variable
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    st.error("❌ Google API Key not found. Please set environment variable: GOOGLE_API_KEY")

# -----------------------------------------------------------
# PATHS
# -----------------------------------------------------------
BASE = project_root
OUT = BASE / "outputs"
DATA = BASE / "data"

FORECAST = OUT / "store_demand_forecast_next7days.csv"
SCHEDULE = OUT / "schedule_by_day.csv"
SUMMARY = OUT / "schedule_summary.json"
EMPLOYEES = DATA / "store_staff_reference.csv"


# -----------------------------------------------------------
# DARK MODE CSS + CHAT UI
# -----------------------------------------------------------
st.set_page_config(page_title="AI Workforce Scheduler", layout="wide")

st.markdown("""
<style>
/* MAIN DARK BACKGROUND */
.stApp {
    background-color: #0b0f14;
    color: #e6eef6;
}

/* NAV MENU COLORS */
.css-1d391kg, .css-1kyxreq {
    background-color: #0b0f14 !important;
}

/* CHAT BUBBLES */
.user-msg {
    background-color: #1e2936;
    padding: 12px;
    border-radius: 10px;
    margin-bottom: 10px;
    width: 80%;
}
.bot-msg {
    background-color: #243447;
    padding: 12px;
    border-radius: 10px;
    margin-bottom: 10px;
    width: 80%;
}
.msg-container {
    display: flex;
    flex-direction: column;
}
</style>
""", unsafe_allow_html=True)


# -----------------------------------------------------------
# HELPERS
# -----------------------------------------------------------
def ask_your_data(question, forecast_df, schedule_df, assign_df, summary_json, api_key):
    import google.generativeai as genai

    genai.configure(api_key=api_key)

    # Convert dataframes → markdown tables
    f_table = forecast_df.to_markdown(index=False) if forecast_df is not None else "No forecast data."
    s_table = schedule_df.to_markdown(index=False) if schedule_df is not None else "No schedule data."
    a_table = assign_df.to_markdown(index=False) if assign_df is not None else "No assignment data."
    summary_text = json.dumps(summary_json, indent=2) if summary_json else "No summary."

    prompt = f"""
You are an expert retail operations analyst. You must answer the user's question STRICTLY using the dataset below.
If the answer cannot be derived from the data, say "I don't have enough information to answer this."

### User Question:
{question}

### Dataset Provided

#### Forecast (7-day)
{f_table}

#### Schedule Summary
{summary_text}

#### Daily Workforce Schedule
{s_table}

#### Detailed Assignments
{a_table}

---

Your response must be:
- Accurate and grounded in this data
- No hallucinations
- Provide numbers, days, employees, or roles if asked

Give the final answer now.
"""

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)

    return response.text

def safe_csv(path):
    try:
        df = pd.read_csv(path)
        df.columns = df.columns.str.strip()
        return df
    except:
        return None


def weather_icon(label):
    icons = {
        "clear": "☀️", "sunny": "☀️", "partly cloudy": "⛅",
        "cloudy": "☁️", "rain": "🌧️", "storm": "⛈️",
        "fog": "🌫️"
     }

    if not isinstance(label, str):
        return "❓"   # handles float, NaN, None, etc.

    l = label.lower()
    for k, v in icons.items():
        if k in l:
            return v
    return "❓"


def currency(x):
    try:
        return f"₹{float(x):,.2f}"
    except:
        return x



# -----------------------------------------------------------
# LEFT NAVIGATION MENU
# -----------------------------------------------------------
with st.sidebar:

    # ---------- MAIN NAVIGATION ----------
    selected = option_menu(
        "AI Workforce Scheduler",
        ["📈 Forecast", "🧑‍🤝‍🧑 Schedule", "🤖 AI Insights", "👥 Employees"],
        icons=["bar-chart", "people", "robot", "person-badge"],
        menu_icon="cast",
        default_index=0,
        styles={
            "container": {"padding": "10px", "background-color": "#0b0f14"},
            "icon": {"color": "#8ab4f7"},
            "nav-link": {"color": "#e6eef6", "font-size": "16px"},
            "nav-link-selected": {"background-color": "#1e2936"},
        }
    )

    # ---------- SPACER TO PUSH SETTINGS TO BOTTOM ----------
    st.write("")
    st.write("")
    st.write("")
    st.write("")
    st.write("")
    

    st.markdown("<hr>", unsafe_allow_html=True)

    # ---------- SETTINGS BUTTON ----------
    if st.button("⚙️ Settings", use_container_width=True):
        st.session_state.show_settings = True

    # ---------- SETTINGS MODAL ----------
    if st.session_state.get("show_settings", False):
        st.subheader("⚙️ Settings")
        st.info("Settings page is under implementation.")
        if st.button("Close Settings"):
            st.session_state.show_settings = False

    st.markdown("<hr>", unsafe_allow_html=True)

    # ---------- FOOTER ----------
    st.markdown(
        """
        <div style='color:#78909C; font-size:13px; padding-top:10px; text-align:center;'>
            Developed by <b>Vighneswar</b><br>
            Version <b>1.0.0</b>
        </div>
        """,
        unsafe_allow_html=True
    )

# =================================================================
# PAGE 1 — FORECAST  (UPDATED WITH DATE PICKER)
# =================================================================
if selected == "📈 Forecast":
    st.header("📈 Customer Demand Forecast")

    df = safe_csv(FORECAST)
    if df is None:
        st.error("❌ Forecast file missing. Run engine first.")
    else:

        # ---------------------------------------------------
        # CLEAN COLUMN NAMES
        # ---------------------------------------------------
        date_col = "ds" if "ds" in df.columns else df.columns[0]
        pred_col = "yhat" if "yhat" in df.columns else df.columns[1]

        df[date_col] = pd.to_datetime(df[date_col])
        df["day"] = df[date_col].dt.day_name().str[:3]

        # Weather column detection
        weather_col = None
        for c in df.columns:
            if "weather" in c.lower():
                weather_col = c
                break

        # ---------------------------------------------------
        # 1️⃣ FORECAST START DATE PICKER (REPLACES RANGE SELECTOR)
        # ---------------------------------------------------
        st.subheader("📅 Select Forecast Start Date")

        min_date = df[date_col].min().date()
        max_date = df[date_col].max().date()

        start_date = st.date_input(
            "Choose start date",
            value=min_date,
            min_value=min_date,
            max_value=max_date
        )

        st.info("Dynamic forecasting from selected start date is under implementation.")

        # Filter only for display
        df_filtered = df[df[date_col] >= pd.to_datetime(start_date)].reset_index(drop=True)

        st.markdown("---")

        # ---------------------------------------------------
        # 2️⃣ WEEKLY CALENDAR BAR WITH WEATHER / HOLIDAY ICONS
        # ---------------------------------------------------
        st.subheader("📅 Weekly Calendar")

        if "selected_day" not in st.session_state:
            st.session_state.selected_day = 0

        cols = st.columns(len(df_filtered))

        for i, row in df_filtered.iterrows():
            w = row.get(weather_col, "Unknown")
            icon = weather_icon(w)

            label = f"{row['day']}\n{row[date_col].strftime('%d %b')}\n{icon}"

            with cols[i]:
                if st.button(label, key=f"cal_{i}"):
                    st.session_state.selected_day = i

        st.markdown("---")

        # ---------------------------------------------------
        # 3️⃣ SELECTED DAY DETAILS (FOOTFALL NUMBER)
        # ---------------------------------------------------
        idx = st.session_state.selected_day
        selected_row = df_filtered.iloc[idx]

        st.subheader(f"📌 {selected_row['day']} — {selected_row[date_col].strftime('%d %B %Y')}")

        k1, k2, k3 = st.columns(3)
        k1.metric("Footfall", f"{int(selected_row[pred_col])}")

        if weather_col:
            k2.metric("Weather", f"{weather_icon(selected_row[weather_col])} {selected_row[weather_col]}")
        else:
            k2.metric("Weather", "N/A")

        occ = selected_row.get("Occasion", None)
        k3.metric("Occasion", occ if (occ and occ != "-") else "None")

        st.markdown("---")

        # ---------------------------------------------------
        # 4️⃣ FOOTFALL TREND LINE CHART (KEPT AS YOU REQUESTED)
        # ---------------------------------------------------
        st.subheader("📈 Footfall Forecast Trend")

        fig = px.line(
            df_filtered,
            x=date_col,
            y=pred_col,
            markers=True,
            title="Forecasted Customer Footfall",
            template="plotly_dark",
        )
        st.plotly_chart(fig, use_container_width=True)
# =================================================================
# PAGE 2 — SCHEDULE (UPDATED WITH ASSIGNMENT DETAILS)
# =================================================================
elif selected == "🧑‍🤝‍🧑 Schedule":
    st.header("🧑‍🤝‍🧑 Workforce Schedule")

    schedule_df = safe_csv(SCHEDULE)

    # NEW: Load detailed assignment file
    ASSIGN_DETAILS = OUT / "assignments_detailed.csv"
    assign_df = safe_csv(ASSIGN_DETAILS)

    if schedule_df is None:
        st.error("❌ Schedule not found.")
    else:
         # ---------------------------------------------------
        # 3️⃣ COST KPIs
        # ---------------------------------------------------
        total_cost = schedule_df["Daily_Cost"].sum()
        total_ot = schedule_df["Daily_OT_Cost"].sum()

        c1, c2 = st.columns(2)
        c1.metric("Total Cost", currency(total_cost))
        c2.metric("Overtime Cost", currency(total_ot))

        st.markdown("---")

        # ---------------------------------------------------
        # 1️⃣ MAIN SCHEDULE TABLE (TOP)
        # ---------------------------------------------------
        st.subheader("📅 Daily Workforce Schedule")
        st.dataframe(schedule_df, height=330, use_container_width=True)

        st.markdown("---")

        # ---------------------------------------------------
        # 2️⃣ NEW — DETAILED ASSIGNMENT TABLE
        # ---------------------------------------------------
        st.subheader("📘 Detailed Employee Assignments")

        if assign_df is None:
            st.warning("Detailed assignment file not found.")
        else:
            st.dataframe(assign_df, height=330, use_container_width=True)

        st.markdown("---")

       

        # ---------------------------------------------------
        # 4️⃣ COST CHART (Additional Info)
        # ---------------------------------------------------
        st.subheader("📊 Daily Cost Trend")

        fig2 = px.bar(
            schedule_df,
            x="Date",
            y="Daily_Cost",
            title="Daily Cost by Date",
            template="plotly_dark"
        )
        st.plotly_chart(fig2, use_container_width=True)

        st.markdown("---")

        # ---------------------------------------------------
        # 5️⃣ SUMMARY DASHBOARD
        # ---------------------------------------------------
        st.subheader("📘 Schedule Insights Dashboard")

        if SUMMARY.exists():
            summary = json.load(open(SUMMARY))

            total_labor = summary.get("Total_Labor_Cost", 0)
            total_ot = summary.get("Total_OT_Cost", 0)
            peak_day = summary.get("Peak_Predicted_Day", "N/A")
            peak_customers = summary.get("Peak_Predicted_Customers", "N/A")
            total_assignments = summary.get("Total_Assignments", "N/A")
            understaffed_count = summary.get("Understaffed_Count", 0)
            understaffed_details = summary.get("Understaffed_Details", [])

            # KPI Cards
            c1, c2, c3 = st.columns(3)
            c3.metric("Understaffed Instances", understaffed_count)
            c1.metric("Peak Predicted Day", peak_day)
            c2.metric("Peak Customers", peak_customers)

            st.markdown("### 📦 Total Assignments")
            st.metric("Assignments Count", total_assignments)

            st.markdown("---")

            # Understaffed section
            with st.expander("⚠️ View Understaffed Role Details (Click to Expand)"):
                if len(understaffed_details) == 0:
                    st.success("No understaffing detected 🎉")
                else:
                    for item in understaffed_details:
                        st.error(
                            f"• **{item.get('Date', 'Unknown')}** — {item.get('Role', 'Unknown')}"
                        )

        else:
            st.error("❌ Summary JSON not found.")

# =================================================================
# PAGE 3 — AI INSIGHTS
# =================================================================
elif selected == "🤖 AI Insights":
    st.header("🤖 Executive Insights Generator")

    # INSIGHT BUTTON
    if st.button("🔮 Generate Executive Summary"):

        if not GOOGLE_API_KEY:
            st.error("❌ Google API Key missing in backend configuration.")
        else:
            st.info("Generating insights using Gemini…")

            try:
                engine = LLMInsightEngine(
                    api_key=GOOGLE_API_KEY,
                    model_name="gemini-2.5-flash"
                )

                result = engine.generate_insights(
                    forecast_csv=str(FORECAST),
                    schedule_csv=str(SCHEDULE),
                    summary_json=str(SUMMARY),
                )

                st.markdown(result)

            except Exception as e:
                st.error(f"Error: {e}")

    st.markdown("---")

    # ---------------------------
    # ASK YOUR DATA – FULLY FUNCTIONAL
    # ---------------------------
    st.subheader("💬 Ask Your Data")

    # Load required datasets
    forecast_df = safe_csv(FORECAST)
    schedule_df = safe_csv(SCHEDULE)
    assign_df = safe_csv(OUT / "assignments_detailed.csv")
    summary_json = json.load(open(SUMMARY)) if SUMMARY.exists() else None

    user_query = st.text_input("Ask a question about your data:", placeholder="e.g., Which day has the highest footfall?")

    if st.button("Ask"):
        if not user_query:
            st.warning("Please enter a question.")

        elif not GOOGLE_API_KEY:
            st.error("Google API Key missing in backend.")

        else:
            with st.spinner("Analyzing data using Gemini..."):
                try:
                    answer = ask_your_data(
                        question=user_query,
                        forecast_df=forecast_df,
                        schedule_df=schedule_df,
                        assign_df=assign_df,
                        summary_json=summary_json,
                        api_key=GOOGLE_API_KEY
                    )

                    # chat bubble output
                    st.markdown(f"""
                    <div class='msg-container'>
                        <div class='user-msg'>User: {user_query}</div>
                        <div class='bot-msg'>AI: {answer}</div>
                    </div>
                    """, unsafe_allow_html=True)

                except Exception as e:
                    st.error(f"Error: {e}")

        # Fake chat bubbles (preview only)
        st.markdown("""
        <div class='msg-container'>
            <div class='user-msg'>User: What is the peak footfall?</div>
            <div class='bot-msg'>AI: The peak footfall is expected on Saturday with 279 customers.</div>
        </div>
        """, unsafe_allow_html=True)


# =================================================================
# PAGE 4 — EMPLOYEES
# =================================================================
elif selected == "👥 Employees":
    st.header("👥 Employee Directory")

    # ---------------------------
    # Top action buttons
    # ---------------------------
    c1, c2 = st.columns([1, 1])
    with c1:
        if st.button("➕ Add Employee"):
            st.info("Add employee feature under implementation.")
    with c2:
        if st.button("➖ Remove Employee"):
            st.info("Remove employee feature under implementation.")

    st.markdown("---")

    emp = safe_csv(EMPLOYEES)
    if emp is None:
        st.error("Employee file missing.")
    else:
        st.dataframe(emp, height=350)
