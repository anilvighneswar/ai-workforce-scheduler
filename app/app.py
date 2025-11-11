import streamlit as st
import pandas as pd
from utils.forecast import load_forecast_data
from utils.scheduler import generate_schedule
from utils.agent import get_insights

# Title of the application
st.title("AI Workforce Scheduler")

# Load data
forecast_data = load_forecast_data()
staff_data = pd.read_csv('data/store_staff_reference.csv')

# Display forecast data
st.subheader("Forecasted Demand")
st.write(forecast_data)

# Generate schedule
if st.button("Generate Schedule"):
    schedule = generate_schedule(forecast_data, staff_data)
    st.subheader("Generated Schedule")
    st.write(schedule)
    
    # Save the schedule to outputs
    schedule.to_csv('outputs/schedule.csv', index=False)

# Get insights
if st.button("Get Insights"):
    insights = get_insights(schedule)
    st.subheader("Insights")
    st.write(insights)