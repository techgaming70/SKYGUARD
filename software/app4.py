import streamlit as st
import streamlit.components.v1 as components
import json

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="SKYGUARD V4.0",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ SKYGUARD V4.0")
st.caption("Universal Drone Coordination & Monitoring Platform")

# ---------------- SIDEBAR ----------------

st.sidebar.title("SKYGUARD CONTROL")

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
    6, 30, 20
)

speed = st.sidebar.slider(
    "Simulation Speed",
    0.2, 3.0, 1.0, 0.2
)

running = st.sidebar.toggle(
    "Start Simulation",
    value=True
)

st.sidebar.divider()

st.sidebar.success("Browser Animation Enabled")

st.sidebar.info(
    "V4.0 uses browser-based animation. "
    "The server does not need to redraw the dashboard "
    "for every animation frame."
)

# ---------------- CONFIGURATION ----------------

config = {
    "mode": mode,
    "count": drone_count,
    "speed": speed,
    "running": running
}

config_json = json.dumps(config)

# ---------------- HTML DASHBOARD ----------------

html = r"""

<!DOCTYPE html>
<html>

<head>

<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background: #0b1220;
    color: white;
    font-family: Arial, sans-serif;
}

.dashboard {
    padding: 15px;
}

.metrics {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-bottom: 15px;
}

.card {
    background: #172338;
    border: 1px solid #263954;
    border-radius: 10px;
    padding: 15px;
}

.card h3 {
    font-size: 13px;
    color: #9eb4d0;
    margin: 0 0 10px;
}

.value {
    font-size: 25px;
    font-weight: bold;
}

.panel {
    background: #111d30;
    border: 1px solid #263954;
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 15px;
}

.panel-title {
    font-size: 18px;
    font-weight: bold;
    margin-bottom: 12px;
}

#airspace {
    width: 100%;
    height: 570px;
    display: block;
    background: #081321;
    border-radius: 8px;
    cursor: grab;
    touch-action: none;
}

#airspace:active {
    cursor: grabbing;
}

.status {
    color: #65e6a2;
    font-size: 13px;
    margin-top: 8px;
}

table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
}

th, td {
    padding: 10px;
    border-bottom: 1px solid #29384c;
    text-align: left;
}

th {
    color: #8eb6e7;
}

.alert {
    padding: 10px;
    background: #452b1c;
    border: 1px solid #a66b32;
    border-radius: 7px;
    margin-bottom: 7px;
}

.safe {
    padding: 12px;
    background: #123a2b;
    border-radius: 7px;
    color: #78efb3;
}

button {
    padding: 8px 14px;
    border: none;
    border-radius: 6px;
    background: #2563eb;
    color: white;
    cursor: pointer;
}

@media(max-width:650px) {
    .metrics {
        grid-template-columns: repeat(2, 1fr);
    }
}

</style>

</head>

<body>

<div class="dashboard">

    <div class="metrics">

        <div class="card">
            <h3>TOTAL DRONES</h3>
            <div class="value" id="total">0</div>
        </div>

        <div class="card">
            <h3>CONNECTED</h3>
            <div class="value" id="connected">0</div>
        </div>

        <div class="card">
            <h3>AVERAGE BATTERY</h3>
            <div class="value" id="battery">0%</div>
        </div>

        <div class="card">
            <h3>PROXIMITY ALERTS</h3>
            <div class="value" id="alerts">0</div>
        </div>

    </div>

    <div class="panel">

        <div class="panel-title">
            🌐 LIVE 3D AIRSPACE
        </div>

        <canvas id="airspace"></canvas>

        <div class="status" id="status">
            Simulation initializing...
        </div>

        <p style="color:#8da3bd;font-size:12px">
            Drag to rotate the view. Scroll to zoom.
        </p>

    </div>

    <div class="panel">

        <div class="panel-title">
            🚨 PROXIMITY MONITORING
        </div>

        <div id="alertList">
            No alerts.
        </div>

        <p style="font-size:11px;color:#9eb4d0">
            Illustrative simulation thresholds only.
            Not certified aviation separation standards.
        </p>

    </div>

    <div class="panel">

        <div class="panel-title">
            📡 FLEET TELEMETRY
        </div>

        <div style="overflow-x:auto">

            <table>

                <thead>
                    <tr>
                        <th>Drone ID</th>
                        <th>X (m)</th>
                        <th>Y (m)</th>
                        <th>Altitude</th>
                        <th>Battery</th>
                        <th>Signal</th>
                    </tr>
                </thead>

                <tbody id="fleetTable"></tbody>

            </table>

        </div>

    </div>

    <button onclick="resetSimulation()">
        Reset Simulation
    </button>

</div>

<script>

const config = __CONFIG__;

const canvas = document.getElementById("airspace");
const ctx = canvas.getContext("2d");

const count = config.count;
const mode = config.mode;
const speed = config.speed;

let running = config.running;
let simulationTime = 0;
let lastTime = performance.now();

let cameraAngle = 0.65;
let cameraTilt = 0.65;
let zoom = 1;

let dragging = false;
let lastX = 0;
let lastY = 0;

let drones = [];

for (let i = 0; i < count; i++) {

    drones.push({
        id: "SG-" + String(i + 1).padStart(3, "0"),
        history: [],
        battery: Math.max(15, 100 - ((i * 7) % 75)),
        color: `hsl(${(i * 360 / count)}, 85%, 65%)`
    });

}

// ---------------- RESIZE ----------------

function resizeCanvas() {

    const rect = canvas.getBoundingClientRect();

    const dpr = window.devicePixelRatio || 1;

    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

}

window.addEventListener("resize", resizeCanvas);

resizeCanvas();

// ---------------- DRONE POSITION ----------------

function getPosition(i, t) {

    const phase = 2 * Math.PI * i / count;

    let x, y, z;

    if (mode === "Drone Show Management") {

        const angle = phase + t * 0.35;

        x = 35 * Math.cos(angle);
        y = 35 * Math.sin(angle);
        z = 25 + 8 * Math.sin(2 * angle);

    }

    else if (mode === "Delivery Management") {

        x = 45 * Math.sin(t * 0.18 + phase);
        y = 45 * Math.cos(t * 0.13 + phase);
        z = 35 + 12 * Math.sin(t * 0.25 + phase);

    }

    else {

        x = 40 * Math.sin(t * 0.12 + phase);
        y = 30 * Math.sin(t * 0.20 + phase * 2);
        z = 30 + 10 * Math.cos(t * 0.16 + phase);

    }

    return {x, y, z};

}

// ---------------- 3D PROJECTION ----------------

function project(x, y, z) {

    const cosA = Math.cos(cameraAngle);
    const sinA = Math.sin(cameraAngle);

    const rx = x * cosA - y * sinA;
    const ry = x * sinA + y * cosA;

    const cosT = Math.cos(cameraTilt);
    const sinT = Math.sin(cameraTilt);

    const vertical = ry * sinT - z * cosT;
    const depth = ry * cosT + z * sinT;

    const scale = 4.2 * zoom * (450 / (450 + depth));

    const cx = canvas.clientWidth / 2;
    const cy = canvas.clientHeight / 2;

    return {
        x: cx + rx * scale,
        y: cy - vertical * scale,
        scale: scale
    };

}

// ---------------- GRID ----------------

function drawGrid() {

    ctx.strokeStyle = "#263b55";
    ctx.lineWidth = 1;

    for (let i = -60; i <= 60; i += 10) {

        let a = project(i, -60, 0);
        let b = project(i, 60, 0);

        ctx.beginPath();
        ctx.moveTo(a.x, a.y);
        ctx.lineTo(b.x, b.y);
        ctx.stroke();

        a = project(-60, i, 0);
        b = project(60, i, 0);

        ctx.beginPath();
        ctx.moveTo(a.x, a.y);
        ctx.lineTo(b.x, b.y);
        ctx.stroke();

    }

}

// ---------------- DRAW DRONES ----------------

function drawDrones(positions) {

    for (let i = 0; i < count; i++) {

        const drone = drones[i];
        const p = positions[i];

        // Trail

        if (drone.history.length > 1) {

            ctx.beginPath();

            drone.history.forEach((point, index) => {

                const projected = project(
                    point.x,
                    point.y,
                    point.z
                );

                if (index === 0) {
                    ctx.moveTo(projected.x, projected.y);
                } else {
                    ctx.lineTo(projected.x, projected.y);
                }

            });

            ctx.strokeStyle = drone.color;
            ctx.globalAlpha = 0.35;
            ctx.lineWidth = 2;
            ctx.stroke();
            ctx.globalAlpha = 1;

        }

        const point = project(p.x, p.y, p.z);

        // Drone marker

        ctx.beginPath();

        ctx.arc(
            point.x,
            point.y,
            Math.max(4, point.scale * 1.5),
            0,
            Math.PI * 2
        );

        ctx.fillStyle = drone.color;
        ctx.shadowColor = drone.color;
        ctx.shadowBlur = 12;
        ctx.fill();
        ctx.shadowBlur = 0;

        // Label

        ctx.fillStyle = "white";
        ctx.font = "11px Arial";
        ctx.fillText(
            drone.id,
            point.x + 8,
            point.y - 8
        );

    }

}

// ---------------- CONFLICT CHECK ----------------

function checkConflicts(positions) {

    let conflicts = [];

    for (let i = 0; i < count; i++) {

        for (let j = i + 1; j < count; j++) {

            const a = positions[i];
            const b = positions[j];

            const dx = a.x - b.x;
            const dy = a.y - b.y;
            const dz = Math.abs(a.z - b.z);

            const horizontal = Math.sqrt(dx*dx + dy*dy);

            if (horizontal < 12 && dz < 6) {

                conflicts.push({
                    first: drones[i].id,
                    second: drones[j].id,
                    distance: horizontal.toFixed(1)
                });

            }

        }

    }

    return conflicts;

}

// ---------------- UPDATE DASHBOARD ----------------

let lastDashboardUpdate = 0;

function updateDashboard(positions, conflicts) {

    const now = performance.now();

    if (now - lastDashboardUpdate < 500) return;

    lastDashboardUpdate = now;

    let batteryTotal = 0;

    let table = "";

    for (let i = 0; i < count; i++) {

        const p = positions[i];

        const d = drones[i];

        batteryTotal += d.battery;

        const signal = i % 9 === 0 ? "Weak" : "Connected";

        table += `
        <tr>
            <td>${d.id}</td>
            <td>${p.x.toFixed(1)}</td>
            <td>${p.y.toFixed(1)}</td>
            <td>${p.z.toFixed(1)} m</td>
            <td>${d.battery}%</td>
            <td>${signal}</td>
        </tr>
        `;

    }

    document.getElementById("total").innerText = count;

    document.getElementById("connected").innerText =
        count - Math.floor(count / 9) - 1;

    document.getElementById("battery").innerText =
        (batteryTotal / count).toFixed(1) + "%";

    document.getElementById("alerts").innerText =
        conflicts.length;

    document.getElementById("fleetTable").innerHTML = table;

    let alertHTML = "";

    if (conflicts.length === 0) {

        alertHTML = '<div class="safe">No potential proximity alerts.</div>';

    } else {

        conflicts.forEach(c => {

            alertHTML += `
            <div class="alert">
                ⚠️ ${c.first} and ${c.second}
                — Horizontal distance: ${c.distance} m
            </div>
            `;

        });

    }

    document.getElementById("alertList").innerHTML = alertHTML;

    document.getElementById("status").innerText =
        running
        ? "● LIVE SIMULATION | Time: " + simulationTime.toFixed(1) + " s"
        : "● SIMULATION PAUSED";

}

// ---------------- ANIMATION ----------------

function animate(now) {

    const delta = Math.min((now - lastTime) / 1000, 0.05);

    lastTime = now;

    if (running) {
        simulationTime += delta * speed;
    }

    const positions = [];

    for (let i = 0; i < count; i++) {

        const p = getPosition(i, simulationTime);

        positions.push(p);

        const history = drones[i].history;

        if (running && now - (drones[i].lastTrail || 0) > 100) {

            history.push({
                x: p.x,
                y: p.y,
                z: p.z
            });

            if (history.length > 35) {
                history.shift();
            }

            drones[i].lastTrail = now;

        }

    }

    ctx.clearRect(
        0,
        0,
        canvas.clientWidth,
        canvas.clientHeight
    );

    drawGrid();

    drawDrones(positions);

    const conflicts = checkConflicts(positions);

    updateDashboard(positions, conflicts);

    requestAnimationFrame(animate);

}

// ---------------- MOUSE CONTROLS ----------------

canvas.addEventListener("pointerdown", e => {

    dragging = true;

    lastX = e.clientX;
    lastY = e.clientY;

});

window.addEventListener("pointerup", () => {

    dragging = false;

});

canvas.addEventListener("pointermove", e => {

    if (!dragging) return;

    cameraAngle += (e.clientX - lastX) * 0.005;

    cameraTilt += (e.clientY - lastY) * 0.005;

    cameraTilt = Math.max(
        0.15,
        Math.min(1.4, cameraTilt)
    );

    lastX = e.clientX;
    lastY = e.clientY;

});

canvas.addEventListener("wheel", e => {

    e.preventDefault();

    zoom *= e.deltaY < 0 ? 1.1 : 0.9;

    zoom = Math.max(0.5, Math.min(2.5, zoom));

}, {passive:false});

// ---------------- RESET ----------------

function resetSimulation() {

    simulationTime = 0;

    drones.forEach(d => {
        d.history = [];
    });

}

// ---------------- START ----------------

requestAnimationFrame(animate);

</script>

</body>

</html>

"""

html = html.replace("__CONFIG__", config_json)

# ---------------- DISPLAY ----------------

components.html(
    html,
    height=1150,
    scrolling=True
)