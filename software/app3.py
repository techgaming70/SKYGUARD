
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import math
from datetime import datetime

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="SKYGUARD V3.0",
    page_icon="🛸",
    layout="wide"
)

st.title("🛡️ SKYGUARD V3.0")
st.caption("Universal Drone Coordination & Monitoring Platform")
st.divider()

# ---------------- SESSION STATE ----------------
if "sim_time" not in st.session_state:
    st.session_state.sim_time = 0.0

if "trail_history" not in st.session_state:
    st.session_state.trail_history = {}

if "running" not in st.session_state:
    st.session_state.running = False

# ---------------- SIDEBAR ----------------
st.sidebar.title("⚙️ Control Panel")

mode = st.sidebar.selectbox(
    "Operating Mode",
    [
        "Delivery Management",
        "Drone Show Management",
        "Surveillance Management"
    ]
)

drone_count = st.sidebar.slider(
    "Number of Drones",
    min_value=6,
    max_value=30,
    value=20
)

speed = st.sidebar.slider(
    "Simulation Speed",
    min_value=0.2,
    max_value=3.0,
    value=1.0,
    step=0.2
)

st.sidebar.divider()

st.sidebar.subheader("Simulation Controls")

st.session_state.running = st.sidebar.toggle(
    "Start Simulation",
    value=st.session_state.running
)

if st.sidebar.button("Reset Simulation", use_container_width=True):
    st.session_state.sim_time = 0.0
    st.session_state.trail_history = {}
    st.session_state.running = False
    st.rerun()

st.sidebar.caption("Simulation only — no real drones are connected.")

# ---------------- DRONE MOVEMENT ----------------
def get_position(i, t, mode):
    """Return simulated x, y and altitude for a drone."""

    phase = 2 * math.pi * i / drone_count

    if mode == "Drone Show Management":
        radius = 35
        angle = phase + t * 0.35

        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        z = 25 + 8 * math.sin(2 * angle)

    elif mode == "Delivery Management":
        x = 45 * math.sin(t * 0.18 + phase)
        y = 45 * math.cos(t * 0.13 + phase)
        z = 35 + 12 * math.sin(t * 0.25 + phase)

    else:
        x = 40 * math.sin(t * 0.12 + phase)
        y = 30 * math.sin(t * 0.20 + phase * 2)
        z = 30 + 10 * math.cos(t * 0.16 + phase)

    return x, y, z

# ---------------- GENERATE FLEET ----------------
def create_fleet(t):
    records = []

    for i in range(drone_count):
        x, y, z = get_position(i, t, mode)

        records.append({
            "Drone ID": f"SG-{i+1:03}",
            "X (m)": round(x, 2),
            "Y (m)": round(y, 2),
            "Altitude (m)": round(z, 2),
            "Battery (%)": max(10, 100 - ((i * 7 + int(t * 2)) % 90)),
            "Signal": "Connected" if i % 9 != 0 else "Weak",
            "Mode": mode
        })

    return pd.DataFrame(records)

# ---------------- CONFLICT SCREENING ----------------
def check_conflicts(df, t):
    alerts = []

    # Illustrative demo thresholds only.
    # These are NOT certified aviation separation standards.
    horizontal_limit = 12
    vertical_limit = 6

    for i in range(len(df)):
        for j in range(i + 1, len(df)):
            dx = df.iloc[i]["X (m)"] - df.iloc[j]["X (m)"]
            dy = df.iloc[i]["Y (m)"] - df.iloc[j]["Y (m)"]
            dz = abs(
                df.iloc[i]["Altitude (m)"] -
                df.iloc[j]["Altitude (m)"]
            )

            horizontal_distance = math.sqrt(dx**2 + dy**2)

            if (
                horizontal_distance < horizontal_limit
                and dz < vertical_limit
            ):
                alerts.append({
                    "Drone 1": df.iloc[i]["Drone ID"],
                    "Drone 2": df.iloc[j]["Drone ID"],
                    "Horizontal Distance (m)": round(
                        horizontal_distance, 2
                    ),
                    "Vertical Difference (m)": round(dz, 2),
                    "Status": "Potential proximity"
                })

    return pd.DataFrame(alerts)

# ---------------- SIMULATION UPDATE ----------------
@st.fragment(run_every=1.0)
def simulation_dashboard():
    if st.session_state.running:
        st.session_state.sim_time += 0.5 * speed

    t = st.session_state.sim_time
    st.write("Simulation running:",
    st.session_state.running)
    st.write("Simulation time:", round(t, 2), "seconds")

    df = create_fleet(t)
    conflicts = check_conflicts(df, t)

    # Store recent trails
    for i in range(drone_count):
        drone_id = f"SG-{i+1:03}"

        if drone_id not in st.session_state.trail_history:
            st.session_state.trail_history[drone_id] = []

        point = (
            df.iloc[i]["X (m)"],
            df.iloc[i]["Y (m)"],
            df.iloc[i]["Altitude (m)"]
        )

        history = st.session_state.trail_history[drone_id]
        history.append(point)

        if len(history) > 10:
            history.pop(0)

    # ---------------- METRICS ----------------
    total = len(df)
    connected = (df["Signal"] == "Connected").sum()
    weak = total - connected
    average_battery = round(df["Battery (%)"].mean(), 1)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Drones", total)
    c2.metric("Connected", int(connected))
    c3.metric("Weak Signals", int(weak))
    c4.metric("Average Battery", f"{average_battery}%")

    st.divider()

    # ---------------- 3D AIRSPACE ----------------
    st.subheader("🌐 Live 3D Airspace")

    fig = go.Figure()

    # Drone trails
    for i in range(drone_count):
        drone_id = f"SG-{i+1:03}"
        history = st.session_state.trail_history[drone_id]

        if len(history) > 1:
            xs = [p[0] for p in history]
            ys = [p[1] for p in history]
            zs = [p[2] for p in history]

            fig.add_trace(go.Scatter3d(
                x=xs,
                y=ys,
                z=zs,
                mode="lines",
                line=dict(width=3),
                name=f"{drone_id} trail",
                showlegend=False,
                hoverinfo="skip"
            ))

    # Drone positions
    fig.add_trace(go.Scatter3d(
        x=df["X (m)"],
        y=df["Y (m)"],
        z=df["Altitude (m)"],
        mode="markers+text",
        text=df["Drone ID"],
        textposition="top center",
        marker=dict(
            size=6,
            color=df["Battery (%)"],
            colorscale="Turbo",
            colorbar=dict(title="Battery %"),
            showscale=True
        ),
        name="Drones",
        hovertemplate=(
            "<b>%{text}</b><br>"
            "X: %{x:.1f} m<br>"
            "Y: %{y:.1f} m<br>"
            "Altitude: %{z:.1f} m"
            "<extra></extra>"
        )
    ))

    fig.update_layout(
        height=650,
        scene=dict(
            xaxis_title="Local X (metres)",
            yaxis_title="Local Y (metres)",
            zaxis_title="Altitude (metres)",
            aspectmode="cube"
        ),
        margin=dict(l=0, r=0, t=20, b=0),
        legend=dict(orientation="h")
    )

    st.plotly_chart(
    fig,
    width="stretch",
    config={
        "displayModeBar": False,
        "scrollZoom": True
    }
)

    st.caption(
        "Coordinates are local simulated values, not real GPS positions."
    )

    # ---------------- ALERTS ----------------
    st.subheader("🚨 Proximity Monitoring")

    if len(conflicts) > 0:
        st.warning(
            f"{len(conflicts)} potential proximity alert(s) detected."
        )
        st.dataframe(conflicts, width="stretch", hide_index=True)
    else:
        st.success("No potential proximity alerts in this simulation step.")

    st.caption(
        "Demo screening only. Thresholds are illustrative, "
        "not certified aviation separation standards."
    )

    # ---------------- FLEET TABLE ----------------
    st.subheader("📡 Fleet Telemetry")

    st.dataframe(
        df,
        width="stretch",
        hide_index=True
    )

    # ---------------- DOWNLOAD ----------------
    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Download Fleet Data (CSV)",
        data=csv,
        file_name="skyguard_fleet_data.csv",
        mime="text/csv"
    )

    st.caption(
        f"Simulation time: {t:.1f} seconds | "
        f"Updated: {datetime.now().strftime('%H:%M:%S')}"
    )

# ---------------- RUN DASHBOARD ----------------
simulation_dashboard()