import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Pandemic Early Warning System",
    page_icon="🦠",
    layout="wide"
)
st.markdown("""
<style>
.stApp {
    background-color: #F4F7FB;
}

h1, h2, h3 {
    color: #17365D;
}

section[data-testid="stSidebar"] {
    background-color: #E5EDF5;
}

div[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #DCE5EF;
}
</style>
""", unsafe_allow_html=True)
# Historical fictional readings
weeks = ["Week 1", "Week 2", "Week 3",
         "Week 4", "Week 5", "Week 6"]

community_a = [45, 25, 30, 45, 55, 65]
community_b = [30, 35, 22, 65, 75, 50]
community_c = [60, 20, 25, 30, 35, 40]

communities = {
    "Community A": community_a,
    "Community B": community_b,
    "Community C": community_c
}

# Website heading
st.title("🦠 Pandemic Early Warning System")
st.caption("Wastewater Surveillance Dashboard | Educational Demonstration")

st.info(
    "This website uses fictional readings to demonstrate "
    "how wastewater surveillance data can be monitored."
)

# Interactive controls
st.sidebar.header("Adjust Latest Readings")

latest_a = st.sidebar.slider(
    "Community A", 0, 100, community_a[-1]
)
latest_b = st.sidebar.slider(
    "Community B", 0, 100, community_b[-1]
)
latest_c = st.sidebar.slider(
    "Community C", 0, 100, community_c[-1]
)

latest_readings = {
    "Community A": latest_a,
    "Community B": latest_b,
    "Community C": latest_c
}

# Warning system
def get_warning(reading):
    if reading < 40:
        return "Normal"
    elif reading < 70:
        return "Watch"
    else:
        return "Investigate"

actions = {
    "Normal": "Continue routine monitoring.",
    "Watch": "Monitor readings more closely.",
    "Investigate": "Recommend further laboratory testing and professional review."
}

warnings = {
    name: get_warning(reading)
    for name, reading in latest_readings.items()
}

# Summary figures
st.header("Community Overview")

normal_count = list(warnings.values()).count("Normal")
watch_count = list(warnings.values()).count("Watch")
investigate_count = list(warnings.values()).count("Investigate")

col1, col2, col3 = st.columns(3)

col1.metric("Normal Communities", normal_count)
col2.metric("Watch Communities", watch_count)
col3.metric("Investigate Communities", investigate_count)

# Individual community results
st.header("Latest Community Readings")

columns = st.columns(3)

for i, (name, reading) in enumerate(latest_readings.items()):
    with columns[i]:
        st.subheader(name)
        st.metric("Viral Signal", reading)
        st.write("Warning:", warnings[name])
        st.write("Suggested action:")
        st.write(actions[warnings[name]])

# Historical graph
st.header("Historical Viral Signal")

historical_data = {
    "Community A": community_a,
    "Community B": community_b,
    "Community C": community_c
}

# Update the latest readings using the sliders
historical_data["Community A"][-1] = latest_a
historical_data["Community B"][-1] = latest_b
historical_data["Community C"][-1] = latest_c

historical_df = pd.DataFrame(
    historical_data,
    index=weeks
)

st.line_chart(historical_df)

# Average and overall status
average_reading = sum(latest_readings.values()) / 3
overall_status = get_warning(average_reading)

st.header("Overall Community Status")

col1, col2 = st.columns(2)
col1.metric("Average Viral Signal", round(average_reading, 2))
col2.metric("Overall Warning", overall_status)

# Future predictions
st.header("Future Predictions")

prediction_weeks = [2, 5, 8, 11, 14]
prediction_data = {}

for name, readings in historical_data.items():
    weekly_change = (readings[-1] - readings[0]) / 5

    predictions = []

    for week in prediction_weeks:
        prediction = readings[-1] + weekly_change * (week - 6)
        predictions.append(round(prediction, 2))

    prediction_data[name] = predictions

prediction_df = pd.DataFrame(
    prediction_data,
    index=prediction_weeks
)

prediction_df.index.name = "Week"

st.dataframe(prediction_df)

st.line_chart(prediction_df)

st.caption(
    "Disclaimer: All readings and predictions are fictional. "
    "The prediction model is a simple mathematical projection, "
    "not a real outbreak forecasting tool."
)
