
import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------------------
# PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="SKYGUARD Control",
    page_icon="🚁",
    layout="wide"
)

# -------------------------------
# CUSTOM DESIGN
# -------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0b1220;
    color: white;
}
[data-testid="stMetric"] {
    background-color: #172338;
    padding: 18px;
    border-radius: 12px;
}
h1, h2, h3 {
    color: #38bdf8;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------
# HEADER
# -------------------------------

st.title("🚁 SKYGUARD")
st.caption("UNIVERSAL INTELLIGENT DRONE TRAFFIC & COORDINATION PLATFORM")

st.divider()

# -------------------------------
# SIDEBAR
# -------------------------------

st.sidebar.title("SKYGUARD MENU")

mode = st.sidebar.selectbox(
    "Select Operating Mode",
    [
        "Delivery Management",
        "Drone Show Management",
        "Surveillance Management"
    ]
)

st.sidebar.success("Simulation System Active")
st.sidebar.divider()

st.sidebar.subheader("Simulation Controls")

simulation_speed = st.sidebar.slider(
    "Simulation Speed",
    min_value=1,
    max_value=10,
    value=3
)

start_simulation = st.sidebar.toggle(
    "Start Drone Simulation",
    value=False
)
# -------------------------------
# SIMULATED DRONE DATA
# -------------------------------

drones = pd.DataFrame({
    "Drone ID": [
        "SKY-001",
        "SKY-002",
        "SKY-003",
        "SKY-004",
        "SKY-005",
        "SKY-006"
    ],
    "Latitude": [
        30.1230, 30.1250, 30.1270,
        30.1220, 30.1290, 30.1260
    ],
    "Longitude": [
        76.1230, 76.1250, 76.1220,
        76.1280, 76.1260, 76.1300
    ],
    "Altitude (m)": [
        40, 50, 35, 60, 45, 55
    ],
    "Speed (m/s)": [
        8, 10, 7, 9, 11, 6
    ],
    "Status": [
        "Active", "Active", "Active",
        "Active", "Active", "Inactive"
    ]
})

# -------------------------------
# DASHBOARD METRICS
# -------------------------------

st.subheader("Airspace Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Drones", len(drones))
col2.metric(
    "Active Drones",
    len(drones[drones["Status"] == "Active"])
)
col3.metric("Potential Conflicts", 1)
col4.metric("Communication", "Online")

st.divider()

# -------------------------------
# DRONE MAP
# -------------------------------


# -------------------------------
# DRONE AIRSPACE MONITORING
# -------------------------------

st.subheader("🌍 Drone Airspace Monitoring")

fig = px.scatter(
    drones,
    x="Longitude",
    y="Latitude",
    color="Status",
    hover_name="Drone ID",
    hover_data=[
        "Altitude (m)",
        "Speed (m/s)"
    ],
    text="Drone ID",
    color_discrete_map={
        "Active": "#22c55e",
        "Inactive": "#ef4444"
    },
    title="Live Drone Position Monitor"
)

fig.update_traces(
    marker=dict(size=16),
    textposition="top center"
)

fig.update_layout(
    height=500,
    template="plotly_dark",
    paper_bgcolor="#0b1220",
    plot_bgcolor="#172338",
    xaxis_title="Longitude",
    yaxis_title="Latitude",
    margin=dict(l=20, r=20, t=60, b=20)
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# -------------------------------
# DRONE INFORMATION
# -------------------------------

st.subheader("📡 Drone Fleet Information")

st.dataframe(
    drones,
    use_container_width=True,
    hide_index=True
)

# -------------------------------
# ALERT SECTION
# -------------------------------

st.subheader("⚠️ Traffic Monitoring Alerts")

st.warning(
    "DEMO ALERT: One illustrative potential flight-path conflict "
    "requires operator review. This is placeholder data, "
    "not a calculated collision prediction."
)

# -------------------------------
# FOOTER
# -------------------------------

st.divider()

st.caption(
    "SKYGUARD | Hardware + Software Drone Coordination Platform | "
    "Prototype Version 0.1"
)
