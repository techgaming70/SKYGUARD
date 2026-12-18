
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np
import time
import math

# ==========================================
# SKYGUARD V0.2
# ==========================================

st.set_page_config(
    page_title="SKYGUARD CONTROL",
    page_icon="🚁",
    layout="wide"
)

# ==========================================
# DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background: #091321;
    color: white;
}
h1, h2, h3 {
    color: #38bdf8;
}
[data-testid="stMetric"] {
    background: #172a40;
    padding: 15px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# SESSION STATE
# ==========================================

if "step" not in st.session_state:
    st.session_state.step = 0

# ==========================================
# HEADER
# ==========================================

st.title("🚁 SKYGUARD")
st.caption("UNIVERSAL INTELLIGENT DRONE TRAFFIC & COORDINATION PLATFORM")

st.divider()

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("SKYGUARD CONTROL")

mode = st.sidebar.selectbox(
    "Operating Mode",
    [
        "Delivery Management",
        "Drone Show Management",
        "Surveillance Management"
    ]
)

simulation_speed = st.sidebar.slider(
    "Simulation Speed",
    1, 10, 3
)

start = st.sidebar.toggle(
    "Start Simulation",
    value=False
)

st.sidebar.info("SIMULATION ENVIRONMENT")

# ==========================================
# INITIAL DRONE DATA
# ==========================================

ids = [
    "SKY-001", "SKY-002", "SKY-003",
    "SKY-004", "SKY-005", "SKY-006"
]

if mode == "Drone Show Management":

    angles = np.linspace(0, 2 * np.pi, 6, endpoint=False)

    drones = pd.DataFrame({
        "Drone ID": ids,
        "X": 76.125 + 0.003 * np.cos(angles),
        "Y": 30.125 + 0.003 * np.sin(angles),
        "Altitude": [40, 42, 44, 46, 48, 50],
        "Speed": [2, 2, 2, 2, 2, 2],
        "Status": ["Active"] * 6
    })

else:

    drones = pd.DataFrame({
        "Drone ID": ids,
        "X": [76.123, 76.125, 76.122,
              76.128, 76.126, 76.130],
        "Y": [30.123, 30.125, 30.127,
              30.122, 30.129, 30.126],
        "Altitude": [40, 50, 35, 60, 45, 55],
        "Speed": [8, 10, 7, 9, 11, 6],
        "Status": ["Active", "Active", "Active",
                   "Active", "Active", "Inactive"]
    })

# ==========================================
# SIMULATION
# ==========================================

if start:

    st.session_state.step += simulation_speed

    t = st.session_state.step / 10

    for i in range(len(drones)):

        if drones.loc[i, "Status"] == "Inactive":
            continue

        if mode == "Drone Show Management":

            angle = 2 * np.pi * i / 6 + t * 0.15

            drones.loc[i, "X"] = (
                76.125 + 0.003 * np.cos(angle)
            )

            drones.loc[i, "Y"] = (
                30.125 + 0.003 * np.sin(angle)
            )

        else:

            drones.loc[i, "X"] += (
                0.00002 * np.cos(t + i)
            )

            drones.loc[i, "Y"] += (
                0.00002 * np.sin(t + i)
            )

# ==========================================
# STORE DRONE DATA
# ==========================================

if "drone_data" not in st.session_state:
    st.session_state.drone_data = {}

for _, drone in drones.iterrows():

    drone_id = drone["Drone ID"]

    if drone_id not in st.session_state.drone_data:
        st.session_state.drone_data[drone_id] = []

    if start:
        st.session_state.drone_data[drone_id].append(
            (drone["X"], drone["Y"])
        )

    if len(st.session_state.drone_data[drone_id]) > 50:
        st.session_state.drone_data[drone_id] = (
            st.session_state.drone_data[drone_id][-50:]
        )

# ==========================================
# METRICS
# ==========================================

active_count = sum(drones["Status"] == "Active")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Drones", len(drones))
col2.metric("Active Drones", active_count)
col3.metric(
    "Potential Conflicts",
    "Simulation analysis"
)
col4.metric(
    "Simulation",
    "Running" if start else "Paused"
)

st.divider()

# ==========================================
# AIRSPACE MAP
# ==========================================

st.subheader("🌍 LIVE DRONE AIRSPACE MONITOR")

fig = go.Figure()

# Flight trails

for _, drone in drones.iterrows():

    drone_id = drone["Drone ID"]

    history = st.session_state.drone_data[drone_id]

    if len(history) > 1:

        trail_x = [p[0] for p in history]
        trail_y = [p[1] for p in history]

        fig.add_trace(go.Scatter(
            x=trail_x,
            y=trail_y,
            mode="lines",
            name=drone_id + " trail",
            showlegend=False
        ))

# Drone markers

fig.add_trace(go.Scatter(
    x=drones["X"],
    y=drones["Y"],
    mode="markers+text",
    text=drones["Drone ID"],
    textposition="top center",
    marker=dict(
        size=17,
        color=[
            "limegreen" if s == "Active" else "red"
            for s in drones["Status"]
        ]
    ),
    name="Drones"
))

fig.update_layout(
    template="plotly_dark",
    height=520,
    xaxis_title="Longitude (simulated)",
    yaxis_title="Latitude (simulated)",
    paper_bgcolor="#091321",
    plot_bgcolor="#172a40"
)

st.plotly_chart(fig, width="stretch")

# ==========================================
# DRONE INFORMATION
# ==========================================

st.subheader("📡 DRONE FLEET INFORMATION")

display_data = drones.rename(columns={
    "X": "Longitude",
    "Y": "Latitude",
    "Altitude": "Altitude (m)",
    "Speed": "Speed (m/s)"
})

st.dataframe(
    display_data,
    width="stretch",
    hide_index=True
)

# ==========================================
# CONFLICT CHECK
# ==========================================

st.subheader("⚠️ TRAFFIC MONITORING")

conflicts = []

active_drones = drones[drones["Status"] == "Active"]

for i in range(len(active_drones)):

    for j in range(i + 1, len(active_drones)):

        a = active_drones.iloc[i]
        b = active_drones.iloc[j]

        horizontal_distance = math.sqrt(
            ((a["X"] - b["X"]) * 111000 *
             math.cos(math.radians(30))) ** 2
            +
            ((a["Y"] - b["Y"]) * 111000) ** 2
        )

        vertical_distance = abs(
            a["Altitude"] - b["Altitude"]
        )

        # Illustrative screening thresholds,
        # not certified aviation separation standards.
        if horizontal_distance < 100 and vertical_distance < 30:

            conflicts.append(
                (a["Drone ID"], b["Drone ID"])
            )

if conflicts:

    for a, b in conflicts:

        st.warning(
            f"Potential proximity alert: {a} and {b}. "
            "Operator review required."
        )

else:

    st.success(
        "No potential proximity alerts in the current sample."
    )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "SKYGUARD V0.2 | Hardware + Software Drone Coordination"
)

# Refresh while running
if start:
    time.sleep(0.5)
    st.rerun()
