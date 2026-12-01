import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(
    page_title="Pandemic Early Warning System",
    page_icon="🦠",
    layout="wide"
)

# ---------- Look and feel (works in light and dark mode) ----------
st.markdown("""
<style>
h1 {
    font-size: 3rem !important;
}

h2 {
    font-size: 2rem !important;
}

div[data-testid="stMetric"] {
    background-color: rgba(128, 128, 128, 0.14);
    padding: 24px;
    border-radius: 18px;
    border: 1px solid rgba(128, 128, 128, 0.35);
}

div[data-testid="stMetricLabel"] p {
    font-size: 1.3rem !important;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    font-size: 3.2rem !important;
    font-weight: 800;
}

div[data-testid="stAlert"] p {
    font-size: 1.2rem !important;
}

.card {
    background-color: rgba(128, 128, 128, 0.14);
    border: 1px solid rgba(128, 128, 128, 0.35);
    border-radius: 18px;
    padding: 26px;
    text-align: center;
    height: 100%;
}

.card-title {
    font-size: 1.5rem;
    font-weight: 700;
    margin-bottom: 4px;
}

.card-label {
    font-size: 1.05rem;
    opacity: 0.8;
}

.card-value {
    font-size: 4rem;
    font-weight: 800;
    line-height: 1.1;
    margin: 6px 0 14px 0;
}

.badge {
    display: inline-block;
    color: white;
    font-size: 1.25rem;
    font-weight: 700;
    padding: 6px 22px;
    border-radius: 999px;
    margin-bottom: 16px;
}

.card-action {
    font-size: 1.2rem;
    line-height: 1.4;
}
</style>
""", unsafe_allow_html=True)

# ---------- Data ----------
weeks = ["Week 1", "Week 2", "Week 3",
         "Week 4", "Week 5", "Week 6"]

community_a = [45, 25, 30, 45, 55, 65]
community_b = [30, 35, 22, 65, 75, 50]
community_c = [60, 20, 25, 30, 35, 40]

COMMUNITY_COLORS = {
    "Community A": "#8B5CF6",
    "Community B": "#F97316",
    "Community C": "#14B8A6"
}

STATUS_COLORS = {
    "Normal": "#16A34A",
    "Watch": "#D97706",
    "Investigate": "#DC2626"
}

community_scale = alt.Scale(
    domain=list(COMMUNITY_COLORS.keys()),
    range=list(COMMUNITY_COLORS.values())
)

status_scale = alt.Scale(
    domain=list(STATUS_COLORS.keys()),
    range=list(STATUS_COLORS.values())
)

# ---------- Heading ----------
st.title("🦠 Pandemic Early Warning System")
st.caption("Wastewater Surveillance Dashboard | Educational Demonstration")

st.info(
    "This website uses fictional readings to demonstrate "
    "how wastewater surveillance data can be monitored."
)

# ---------- Sliders ----------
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

# ---------- Warning system ----------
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

# ---------- Summary figures ----------
st.header("Community Overview")

normal_count = list(warnings.values()).count("Normal")
watch_count = list(warnings.values()).count("Watch")
investigate_count = list(warnings.values()).count("Investigate")

col1, col2, col3 = st.columns(3)

col1.metric("🟢 Normal Communities", normal_count)
col2.metric("🟠 Watch Communities", watch_count)
col3.metric("🔴 Investigate Communities", investigate_count)

# ---------- Individual community cards ----------
st.header("Latest Community Readings")

columns = st.columns(3)

for i, (name, reading) in enumerate(latest_readings.items()):
    status = warnings[name]
    color = STATUS_COLORS[status]
    card_html = (
        '<div class="card">'
        f'<div class="card-title">{name}</div>'
        '<div class="card-label">Viral Signal</div>'
        f'<div class="card-value">{reading}</div>'
        f'<div class="badge" style="background-color:{color};">{status}</div>'
        '<div class="card-label">Suggested action</div>'
        f'<div class="card-action">{actions[status]}</div>'
        '</div>'
    )
    with columns[i]:
        st.markdown(card_html, unsafe_allow_html=True)

# ---------- Current readings bar chart ----------
st.header("Current Readings by Community")

bar_df = pd.DataFrame({
    "Community": list(latest_readings.keys()),
    "Viral Signal": list(latest_readings.values()),
    "Status": [warnings[n] for n in latest_readings]
})

bar_chart = alt.Chart(bar_df).mark_bar(
    cornerRadiusTopLeft=12,
    cornerRadiusTopRight=12,
    size=90
).encode(
    x=alt.X("Community:N", axis=alt.Axis(labelAngle=0, title=None, labelFontSize=15)),
    y=alt.Y("Viral Signal:Q", scale=alt.Scale(domain=[0, 100]),
            axis=alt.Axis(labelFontSize=14, titleFontSize=15)),
    color=alt.Color("Status:N", scale=status_scale,
                    legend=alt.Legend(orient="bottom", title=None, labelFontSize=15)),
    tooltip=["Community", "Viral Signal", "Status"]
).properties(height=360)

st.altair_chart(bar_chart)

# ---------- Historical graph ----------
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

historical_df = pd.DataFrame(historical_data, index=weeks)
historical_df.index.name = "Week"

history_long = historical_df.reset_index().melt(
    "Week", var_name="Community", value_name="Viral Signal"
)

threshold_df = pd.DataFrame({
    "Level": [40, 70],
    "Name": ["Watch level (40)", "Investigate level (70)"]
})

threshold_lines = alt.Chart(threshold_df).mark_rule(
    strokeDash=[8, 6], strokeWidth=2
).encode(
    y="Level:Q",
    color=alt.Color(
        "Name:N",
        scale=alt.Scale(
            domain=["Watch level (40)", "Investigate level (70)"],
            range=["#D97706", "#DC2626"]
        ),
        legend=alt.Legend(orient="bottom", title=None, labelFontSize=14)
    )
)

history_lines = alt.Chart(history_long).mark_line(
    strokeWidth=4,
    interpolate="monotone",
    point=alt.OverlayMarkDef(size=110, filled=True)
).encode(
    x=alt.X("Week:N", sort=weeks,
            axis=alt.Axis(labelAngle=0, title=None, labelFontSize=14)),
    y=alt.Y("Viral Signal:Q", scale=alt.Scale(domain=[0, 100]),
            axis=alt.Axis(labelFontSize=14, titleFontSize=15)),
    color=alt.Color("Community:N", scale=community_scale,
                    legend=alt.Legend(orient="bottom", title=None, labelFontSize=15)),
    tooltip=["Week", "Community", "Viral Signal"]
)

st.altair_chart(
    alt.layer(threshold_lines, history_lines)
    .resolve_scale(color="independent")
    .properties(height=420)
)

# ---------- Average and overall status ----------
average_reading = sum(latest_readings.values()) / 3
overall_status = get_warning(average_reading)

st.header("Overall Community Status")

col1, col2 = st.columns(2)
col1.metric("Average Viral Signal", round(average_reading, 2))
col2.metric("Overall Warning", overall_status)

# ---------- Future predictions ----------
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

prediction_df = pd.DataFrame(prediction_data, index=prediction_weeks)
prediction_df.index.name = "Week"

st.dataframe(prediction_df)

prediction_long = prediction_df.reset_index().melt(
    "Week", var_name="Community", value_name="Predicted Signal"
)

prediction_chart = alt.Chart(prediction_long).mark_line(
    strokeWidth=4,
    interpolate="monotone",
    point=alt.OverlayMarkDef(size=110, filled=True)
).encode(
    x=alt.X("Week:O", axis=alt.Axis(labelAngle=0, title="Predicted week",
                                    labelFontSize=14, titleFontSize=15)),
    y=alt.Y("Predicted Signal:Q",
            axis=alt.Axis(labelFontSize=14, titleFontSize=15)),
    color=alt.Color("Community:N", scale=community_scale,
                    legend=alt.Legend(orient="bottom", title=None, labelFontSize=15)),
    tooltip=["Week", "Community", "Predicted Signal"]
).properties(height=420)

st.altair_chart(prediction_chart)

st.caption(
    "Disclaimer: All readings and predictions are fictional. "
    "The prediction model is a simple mathematical projection, "
    "not a real outbreak forecasting tool."
)
