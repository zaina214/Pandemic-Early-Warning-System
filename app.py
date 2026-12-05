import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(
    page_title="Pandemic Early Warning System",
    page_icon="🦠",
    layout="wide"
)

# ---------- Detect light or dark mode ----------
try:
    IS_DARK = st.context.theme.type == "dark"
except Exception:
    IS_DARK = False

# Heading colour for "Latest Viral Signal Readings"
LATEST_COLOR = "#ADE8F4" if IS_DARK else "#0096C7"

# ---------- Look and feel (works in light and dark mode) ----------
# Sizes (in pt). Text under a heading = heading size minus 2.5pt.
#   Section headings: 20pt  ->  text under them: 17.5pt
#   Subtitle:         20pt  ->  text under it:   17.5pt
css = """
<style>
h1 {
    font-size: 3rem !important;
}

h2 {
    font-size: 20pt !important;
}

.subtitle {
    font-size: 20pt;
    font-weight: 600;
    margin-top: -6px;
}

.desc {
    font-size: 17.5pt;
    font-weight: 400;
    line-height: 1.5;
    margin: 6px 0 18px 0;
}

.big-heading {
    font-size: 30pt;
    font-weight: 800;
    color: __LATEST_COLOR__;
    margin: 28px 0 12px 0;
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
""".replace("__LATEST_COLOR__", LATEST_COLOR)

st.markdown(css, unsafe_allow_html=True)

# ---------- Data ----------
# Samples are collected every 3 days, all within 15 days.
# Viral signal uses a scale modelled on the CDC Wastewater Viral Activity
# Level (WVAL) for COVID-19:
#   Normal      = up to 4.9   (very low / low)
#   Watch       = 4.9 to 7.9  (moderate)
#   Investigate = above 7.9   (high / very high)
NORMAL_LIMIT = 4.9
WATCH_LIMIT = 7.9

test_days = [3, 6, 9, 12, 15]

community_a = [2.4, 2.9, 3.8, 5.1, 6.3]
community_b = [3.1, 4.6, 6.8, 9.4, 8.6]
community_c = [3.4, 2.8, 2.5, 2.2, 2.0]

COMMUNITY_COLORS = {
    "Community A": "#4B0082",
    "Community B": "#0B6623",
    "Community C": "#1E90FF"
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

# ---------- Heading ----------
st.title("🦠 Pandemic Early Warning System 🧪")

st.markdown(
    '<div class="subtitle">'
    'Wastewater Surveillance Dashboard | Educational Demonstration'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="desc">'
    'Showing the viral signal taken from the Wastewater Surveillance System '
    'to predict whether a community is approaching a pandemic and what type '
    'of help is needed.'
    '</div>',
    unsafe_allow_html=True
)

st.info(
    "This website uses fictional readings to demonstrate "
    "how wastewater surveillance data can be monitored."
)

# ---------- Sliders ----------
st.sidebar.header("Adjust Latest Readings")

latest_a = st.sidebar.slider(
    "Community A", 0.0, 15.0, float(community_a[-1]), step=0.1
)
latest_b = st.sidebar.slider(
    "Community B", 0.0, 15.0, float(community_b[-1]), step=0.1
)
latest_c = st.sidebar.slider(
    "Community C", 0.0, 15.0, float(community_c[-1]), step=0.1
)

latest_readings = {
    "Community A": latest_a,
    "Community B": latest_b,
    "Community C": latest_c
}

# ---------- Warning system ----------
def get_warning(reading):
    if reading <= NORMAL_LIMIT:
        return "Normal"
    elif reading <= WATCH_LIMIT:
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
st.markdown(
    '<div class="big-heading">Latest Viral Signal Readings</div>',
    unsafe_allow_html=True
)

columns = st.columns(3)

for i, (name, reading) in enumerate(latest_readings.items()):
    status = warnings[name]
    badge_color = STATUS_COLORS[status]
    community_color = COMMUNITY_COLORS[name]
    card_html = (
        f'<div class="card" style="border-top: 8px solid {community_color};">'
        f'<div class="card-title">{name}</div>'
        '<div class="card-label">Viral Signal</div>'
        f'<div class="card-value">{reading:.1f}</div>'
        f'<div class="badge" style="background-color:{badge_color};">{status}</div>'
        '<div class="card-label">Suggested action</div>'
        f'<div class="card-action">{actions[status]}</div>'
        '</div>'
    )
    with columns[i]:
        st.markdown(card_html, unsafe_allow_html=True)

# ---------- Shared chart pieces ----------
threshold_df = pd.DataFrame({
    "Level": [NORMAL_LIMIT, WATCH_LIMIT],
    "Name": [f"Watch level ({NORMAL_LIMIT})",
             f"Investigate level ({WATCH_LIMIT})"]
})

threshold_lines = alt.Chart(threshold_df).mark_rule(
    strokeDash=[8, 6], strokeWidth=2
).encode(
    y="Level:Q",
    color=alt.Color(
        "Name:N",
        scale=alt.Scale(
            domain=list(threshold_df["Name"]),
            range=["#D97706", "#DC2626"]
        ),
        legend=alt.Legend(orient="bottom", title=None, labelFontSize=14)
    )
)

def make_line_chart(data, x_values, x_title, y_name, y_max):
    x_axis = alt.Axis(
        values=x_values,
        labelExpr="'Day ' + datum.value",
        labelFontSize=14,
        title=x_title,
        titleFontSize=15
    )
    x_enc = alt.X("Day:Q", axis=x_axis,
                  scale=alt.Scale(domain=[min(x_values) - 1, max(x_values) + 1]))
    y_enc = alt.Y(f"{y_name}:Q",
                  scale=alt.Scale(domain=[0, y_max]),
                  axis=alt.Axis(labelFontSize=14, titleFontSize=15))

    lines = alt.Chart(data).mark_line(
        strokeWidth=4,
        interpolate="monotone",
        point=alt.OverlayMarkDef(size=120, filled=True)
    ).encode(
        x=x_enc,
        y=y_enc,
        color=alt.Color("Community:N", scale=community_scale,
                        legend=alt.Legend(orient="bottom", title=None,
                                          labelFontSize=15)),
        tooltip=["Day", "Community", alt.Tooltip(f"{y_name}:Q", format=".1f")]
    )

    layers = [threshold_lines]

    # A soft light glow under the lines so dark colours stay visible in dark mode
    if IS_DARK:
        glow = alt.Chart(data).mark_line(
            strokeWidth=10,
            interpolate="monotone",
            color="white",
            opacity=0.28
        ).encode(x=x_enc, y=y_enc, detail="Community:N")
        layers.append(glow)

    layers.append(lines)

    return (
        alt.layer(*layers)
        .resolve_scale(color="independent")
        .properties(height=420)
    )

# ---------- Historical graph (15 days) ----------
st.header("Historical Viral Signal (15 Days)")

historical_data = {
    "Community A": community_a,
    "Community B": community_b,
    "Community C": community_c
}

# Update the latest readings using the sliders
historical_data["Community A"][-1] = latest_a
historical_data["Community B"][-1] = latest_b
historical_data["Community C"][-1] = latest_c

historical_df = pd.DataFrame(historical_data, index=test_days)
historical_df.index.name = "Day"

history_long = historical_df.reset_index().melt(
    "Day", var_name="Community", value_name="Viral Signal"
)

st.altair_chart(
    make_line_chart(history_long, test_days, "Day of testing", "Viral Signal", 15)
)

# ---------- Average and overall status ----------
average_reading = sum(latest_readings.values()) / 3
overall_status = get_warning(average_reading)

st.header("Overall Community Status")

col1, col2 = st.columns(2)
col1.metric("Average Viral Signal", round(average_reading, 2))
col2.metric("Overall Warning", overall_status)

# ---------- Future predictions (days) ----------
st.header("Future Predictions")

st.markdown(
    '<div class="desc">'
    'These predictions come from a simple trend projection. For each community, '
    'the change in viral signal between the first test (Day 3) and the latest '
    'test (Day 15) is averaged into a daily rate of change. That daily rate is '
    'then carried forward from the latest reading to estimate the signal on '
    'Days 18, 21, 24, 27 and 30. It assumes the current trend continues '
    'unchanged, so it is a demonstration and not a real forecast.'
    '</div>',
    unsafe_allow_html=True
)

prediction_days = [18, 21, 24, 27, 30]
prediction_data = {}

for name, readings in historical_data.items():
    daily_change = (readings[-1] - readings[0]) / (test_days[-1] - test_days[0])

    predictions = []

    for day in prediction_days:
        prediction = readings[-1] + daily_change * (day - test_days[-1])
        predictions.append(round(max(prediction, 0), 1))

    prediction_data[name] = predictions

prediction_df = pd.DataFrame(prediction_data, index=prediction_days)
prediction_df.index.name = "Day"

display_df = prediction_df.copy()
display_df.index = [f"Day {d}" for d in prediction_days]
display_df.index.name = "Day"

st.dataframe(display_df.style.format("{:.1f}"))

prediction_long = prediction_df.reset_index().melt(
    "Day", var_name="Community", value_name="Predicted Signal"
)

predicted_max = max(15, float(prediction_long["Predicted Signal"].max()) + 1)

st.altair_chart(
    make_line_chart(prediction_long, prediction_days, "Predicted day",
                    "Predicted Signal", predicted_max)
)

st.caption(
    "Disclaimer: All readings and predictions are fictional. "
    "Warning levels are modelled on the CDC Wastewater Viral Activity Level "
    "categories for COVID-19. The prediction model is a simple mathematical "
    "projection, not a real outbreak forecasting tool."
)
