import streamlit as st
import streamlit.components.v1 as components
import json

st.set_page_config(
    page_title="SKYGUARD V8.0",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ SKYGUARD V8.0")
st.caption("Intelligent Drone Traffic Management System | Predictive Simulation")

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

count = st.sidebar.slider(
    "Number of Drones", 6, 30, 20
)

speed = st.sidebar.slider(
    "Simulation Speed", 0.2, 3.0, 1.0, 0.2
)

running = st.sidebar.toggle(
    "Start Simulation", value=True
)

selected = st.sidebar.selectbox(
    "Track Drone",
    [f"SG-{i+1:03}" for i in range(count)]
)

camera = st.sidebar.radio(
    "Camera",
    ["Overview", "Follow Selected Drone"]
)

st.sidebar.divider()

show_zones = st.sidebar.toggle(
    "Show Airspace Zones", value=True
)

show_network = st.sidebar.toggle(
    "Show Communication Network", value=True
)

st.sidebar.divider()
st.sidebar.subheader("Predictive Simulation")
show_predictions = st.sidebar.toggle(
    "Show Future Predictions", value=True
)
prediction_horizon = st.sidebar.slider(
    "Prediction Horizon (simulated seconds)", 2, 10, 5
)

config = {
    "mode": mode,
    "count": count,
    "speed": speed,
    "running": running,
    "selected": selected,
    "camera": camera,
    "zones": show_zones,
    "network": show_network,
    "predictions": show_predictions,
    "prediction_horizon": prediction_horizon
}

# ---------------- HTML ----------------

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
    font-family: Arial;
}

.dashboard {
    padding: 15px;
}

.metrics {
    display: grid;
    grid-template-columns: repeat(4,1fr);
    gap: 12px;
    margin-bottom: 15px;
}

.card, .panel {
    background: #172338;
    border: 1px solid #263954;
    border-radius: 10px;
    padding: 15px;
}

.card h3 {
    color: #9eb4d0;
    font-size: 12px;
}

.value {
    font-size: 25px;
    font-weight: bold;
}

.panel {
    margin-bottom: 15px;
    background: #111d30;
}

.title {
    font-size: 18px;
    font-weight: bold;
    margin-bottom: 12px;
}

#airspace {
    width: 100%;
    height: 580px;
    display: block;
    background: #081321;
    border-radius: 8px;
    touch-action: none;
    cursor: grab;
}

.details {
    display: grid;
    grid-template-columns: repeat(3,1fr);
    gap: 10px;
}

.detail {
    background: #1a2a40;
    padding: 12px;
    border-radius: 7px;
}

.detail small {
    color: #9eb4d0;
}

.detail strong {
    display: block;
    margin-top: 6px;
    font-size: 18px;
}

table {
    width: 100%;
    border-collapse: collapse;
}

td, th {
    text-align: left;
    padding: 10px;
    border-bottom: 1px solid #29384c;
    font-size: 13px;
}

th {
    color: #8eb6e7;
}

.safe {
    background: #123a2b;
    color: #78efb3;
    padding: 12px;
    border-radius: 7px;
}

.alert {
    background: #452b1c;
    padding: 10px;
    border-radius: 7px;
    margin-bottom: 7px;
}

.feed-row {
    background: #1a2a40;
    border-left: 3px solid #60a5fa;
    padding: 9px 11px;
    border-radius: 5px;
    margin-bottom: 7px;
    font-size: 12px;
}
.feed-time { color: #8eb6e7; margin-right: 8px; }
.feed-kind { color: #78efb3; font-weight: bold; margin-right: 7px; }
.route-row {
    background: #263247;
    padding: 10px;
    border-radius: 6px;
    margin-bottom: 7px;
    font-size: 12px;
}
.forecast-row {
    background: #1a2a40;
    border-left: 3px solid #a78bfa;
    padding: 10px;
    border-radius: 6px;
    margin-bottom: 7px;
    font-size: 12px;
}
.risk-high { color: #fca5a5; font-weight: bold; }
.risk-medium { color: #fcd34d; font-weight: bold; }
.risk-low { color: #86efac; font-weight: bold; }

.status {
    color: #65e6a2;
    font-size: 13px;
    margin-top: 8px;
}

@media(max-width:650px) {
    .metrics {
        grid-template-columns: repeat(2,1fr);
    }
    .details {
        grid-template-columns: repeat(2,1fr);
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
            <h3>NETWORK LINKS</h3>
            <div class="value" id="links">0</div>
        </div>

        <div class="card">
            <h3>PROXIMITY ALERTS</h3>
            <div class="value" id="alerts">0</div>
        </div>

    </div>

    <div class="panel">

        <div class="title">
            🌐 3D AIRSPACE COMMAND CENTRE
        </div>

        <canvas id="airspace"></canvas>

        <div class="status" id="status"></div>

        <p style="color:#9eb4d0;font-size:12px">
            Drag to rotate. Scroll to zoom.
        </p>

    </div>

    <div class="panel">

        <div class="title">
            📡 COMMUNICATION NETWORK
        </div>

        <div class="details">

            <div class="detail">
                <small>NETWORK STATUS</small>
                <strong id="networkStatus">Active</strong>
            </div>

            <div class="detail">
                <small>SIMULATED LINKS</small>
                <strong id="linkCount">0</strong>
            </div>

            <div class="detail">
                <small>COMMAND SERVER</small>
                <strong>Online</strong>
            </div>

        </div>

        <p style="color:#9eb4d0;font-size:12px">
            Communication lines represent simulated logical connections,
            not real radio links.
        </p>

    </div>

    <div class="panel">

        <div class="title">
            🛰️ SIMULATED MESSAGE BUS
        </div>

        <div class="details">
            <div class="detail">
                <small>MESSAGES PROCESSED</small>
                <strong id="messageCount">0</strong>
            </div>
            <div class="detail">
                <small>LAST SERVER SYNC</small>
                <strong id="serverSync">Waiting</strong>
            </div>
            <div class="detail">
                <small>COORDINATION ENGINE</small>
                <strong id="engineStatus">Ready</strong>
            </div>
        </div>

        <div id="messageFeed" style="margin-top:12px"></div>

        <p style="color:#9eb4d0;font-size:11px">
            Messages are generated locally by this browser simulation.
            No real drone, radio, or server communication occurs.
        </p>

    </div>

    <div class="panel">

        <div class="title">
            🧭 SIMULATED ROUTE RECOMMENDATIONS
        </div>

        <div id="routeSuggestions">
            <div class="safe">No recommendations generated yet.</div>
        </div>

        <p style="color:#9eb4d0;font-size:11px">
            Suggestions are visual demonstrations only. They do not change
            drone paths or provide real-world flight instructions.
        </p>

    </div>

    <div class="panel">

        <div class="title">
            🔮 PREDICTIVE COORDINATION (SIMULATION)
        </div>

        <div class="details">
            <div class="detail">
                <small>FORECAST HORIZON</small>
                <strong id="forecastHorizon">5 s</strong>
            </div>
            <div class="detail">
                <small>FUTURE ALERT PAIRS</small>
                <strong id="futureAlertCount">0</strong>
            </div>
            <div class="detail">
                <small>HIGHEST FORECAST RISK</small>
                <strong id="highestRisk">None</strong>
            </div>
        </div>

        <div id="forecastList" style="margin-top:12px"></div>

        <p style="color:#9eb4d0;font-size:11px">
            Forecasts evaluate the known mathematical motion in this demo.
            They are not validated predictions of real aircraft movement and
            must not be used for navigation or flight decisions.
        </p>

    </div>

    <div class="panel">

        <div class="title">
            🎯 INDIVIDUAL DRONE TRACKING
        </div>

        <h3 id="droneName">SG-001</h3>

        <div class="details">

            <div class="detail">
                <small>POSITION X</small>
                <strong id="posX">0</strong>
            </div>

            <div class="detail">
                <small>POSITION Y</small>
                <strong id="posY">0</strong>
            </div>

            <div class="detail">
                <small>ALTITUDE</small>
                <strong id="posZ">0</strong>
            </div>

            <div class="detail">
                <small>BATTERY</small>
                <strong id="battery">100%</strong>
            </div>

            <div class="detail">
                <small>SIGNAL</small>
                <strong id="signal">Connected</strong>
            </div>

            <div class="detail">
                <small>CAMERA</small>
                <strong id="camera">Overview</strong>
            </div>

        </div>

    </div>

    <div class="panel">

        <div class="title">
            🚨 PROXIMITY MONITORING
        </div>

        <div id="alertList"></div>

        <p style="color:#9eb4d0;font-size:11px">
            Illustrative simulation thresholds only.
            Not certified aviation separation standards.
        </p>

    </div>

    <div class="panel">

        <div class="title">
            📋 FLEET TELEMETRY
        </div>

        <div style="overflow-x:auto">

            <table>

                <thead>
                    <tr>
                        <th>ID</th>
                        <th>X</th>
                        <th>Y</th>
                        <th>Altitude</th>
                        <th>Battery</th>
                        <th>Signal</th>
                    </tr>
                </thead>

                <tbody id="fleetTable"></tbody>

            </table>

        </div>

    </div>

</div>

<script>

const config = __CONFIG__;

const canvas = document.getElementById("airspace");
const ctx = canvas.getContext("2d");

const count = config.count;
const selectedIndex =
    parseInt(config.selected.split("-")[1]) - 1;

let simulationTime = 0;
let lastTime = performance.now();

let angle = 0.65;
let tilt = 0.65;
let zoom = 1;

let dragging = false;
let lastX = 0;
let lastY = 0;

let drones = [];

for (let i = 0; i < count; i++) {

    drones.push({

        id: "SG-" + String(i+1).padStart(3,"0"),

        battery: Math.max(15,100-(i*7)%75),

        history: [],

        color: `hsl(${i*360/count},85%,65%)`

    });

}

// ---------------- RESIZE ----------------

function resizeCanvas() {

    const rect = canvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;

    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;

    ctx.setTransform(dpr,0,0,dpr,0,0);

}

window.addEventListener("resize",resizeCanvas);
resizeCanvas();

// ---------------- DRONE POSITIONS ----------------

function position(i,t) {

    const phase = 2*Math.PI*i/count;

    let x,y,z;

    if(config.mode === "Drone Show Management") {

        const a = phase+t*0.35;

        x = 35*Math.cos(a);
        y = 35*Math.sin(a);
        z = 25+8*Math.sin(2*a);

    }

    else if(config.mode === "Delivery Management") {

        x = 45*Math.sin(t*0.18+phase);
        y = 45*Math.cos(t*0.13+phase);
        z = 35+12*Math.sin(t*0.25+phase);

    }

    else {

        x = 40*Math.sin(t*0.12+phase);
        y = 30*Math.sin(t*0.20+phase*2);
        z = 30+10*Math.cos(t*0.16+phase);

    }

    return {x,y,z};

}

// ---------------- PROJECTION ----------------

function project(x,y,z,target) {

    if(config.camera==="Follow Selected Drone") {

        x-=target.x;
        y-=target.y;
        z-=target.z;

    }

    const rx=x*Math.cos(angle)-y*Math.sin(angle);
    const ry=x*Math.sin(angle)+y*Math.cos(angle);

    const vertical=ry*Math.sin(tilt)-z*Math.cos(tilt);
    const depth=ry*Math.cos(tilt)+z*Math.sin(tilt);

    const scale=4.2*zoom*(450/(450+depth));

    return {

        x:canvas.clientWidth/2+rx*scale,
        y:canvas.clientHeight/2-vertical*scale,
        scale

    };

}

// ---------------- AIRSPACE ZONES ----------------

function drawZone(cx,cy,radius,color,target,label) {

    const points=[];

    for(let a=0;a<=Math.PI*2+0.01;a+=0.1) {

        points.push(
            project(
                cx+radius*Math.cos(a),
                cy+radius*Math.sin(a),
                0,
                target
            )
        );

    }

    ctx.beginPath();

    points.forEach((p,i)=>{

        if(i===0) ctx.moveTo(p.x,p.y);
        else ctx.lineTo(p.x,p.y);

    });

    ctx.closePath();

    ctx.fillStyle=color;
    ctx.strokeStyle=color.replace("0.12","0.8");

    ctx.lineWidth=2;

    ctx.fill();
    ctx.stroke();

    const labelPoint=project(cx,cy,0,target);

    ctx.fillStyle="white";
    ctx.font="12px Arial";

    ctx.fillText(label,labelPoint.x,labelPoint.y);

}

function drawZones(target) {

    if(!config.zones) return;

    drawZone(
        -30,-20,18,
        "rgba(239,68,68,0.12)",
        target,
        "RESTRICTED"
    );

    drawZone(
        30,25,18,
        "rgba(234,179,8,0.12)",
        target,
        "CAUTION"
    );

    drawZone(
        0,0,58,
        "rgba(34,197,94,0.06)",
        target,
        "OPERATIONAL"
    );

}

// ---------------- GRID ----------------

function drawGrid(target) {

    ctx.strokeStyle="#263b55";
    ctx.lineWidth=1;

    for(let i=-60;i<=60;i+=10) {

        let a=project(i,-60,0,target);
        let b=project(i,60,0,target);

        ctx.beginPath();
        ctx.moveTo(a.x,a.y);
        ctx.lineTo(b.x,b.y);
        ctx.stroke();

        a=project(-60,i,0,target);
        b=project(60,i,0,target);

        ctx.beginPath();
        ctx.moveTo(a.x,a.y);
        ctx.lineTo(b.x,b.y);
        ctx.stroke();

    }

}

// ---------------- COMMUNICATION NETWORK ----------------

function drawNetwork(positions,target) {

    if(!config.network) return;

    const server=project(0,0,0,target);

    // Central command server

    ctx.beginPath();
    ctx.arc(server.x,server.y,9,0,Math.PI*2);

    ctx.fillStyle="#ffffff";
    ctx.shadowColor="#60a5fa";
    ctx.shadowBlur=15;
    ctx.fill();
    ctx.shadowBlur=0;

    ctx.fillStyle="white";
    ctx.font="12px Arial";
    ctx.fillText("SKYGUARD SERVER",server.x+12,server.y);

    // Simulated network connections

    for(let i=0;i<count;i++) {

        const p=project(
            positions[i].x,
            positions[i].y,
            positions[i].z,
            target
        );

        ctx.beginPath();

        ctx.moveTo(server.x,server.y);
        ctx.lineTo(p.x,p.y);

        ctx.strokeStyle="rgba(96,165,250,0.22)";
        ctx.lineWidth=1;
        ctx.stroke();

        // Selected drone connection

        if(i===selectedIndex) {

            ctx.beginPath();
            ctx.moveTo(server.x,server.y);
            ctx.lineTo(p.x,p.y);

            ctx.strokeStyle="#ffffff";
            ctx.lineWidth=2;
            ctx.stroke();

        }

    }

    // Illustrative drone-to-drone links:
    // Adjacent drones in the fleet list.

    for(let i=0;i<count-1;i++) {

        const a=project(
            positions[i].x,
            positions[i].y,
            positions[i].z,
            target
        );

        const b=project(
            positions[i+1].x,
            positions[i+1].y,
            positions[i+1].z,
            target
        );

        ctx.beginPath();
        ctx.moveTo(a.x,a.y);
        ctx.lineTo(b.x,b.y);

        ctx.strokeStyle="rgba(34,197,94,0.28)";
        ctx.lineWidth=1;
        ctx.stroke();

    }

}

// ---------------- DRONE DRAWING ----------------

function drawDrones(positions,target) {

    for(let i=0;i<count;i++) {

        const d=drones[i];
        const p=positions[i];

        if(d.history.length>1) {

            ctx.beginPath();

            d.history.forEach((point,index)=>{

                const q=project(
                    point.x,point.y,point.z,target
                );

                if(index===0) ctx.moveTo(q.x,q.y);
                else ctx.lineTo(q.x,q.y);

            });

            ctx.strokeStyle=d.color;
            ctx.globalAlpha=0.35;
            ctx.stroke();
            ctx.globalAlpha=1;

        }

        const q=project(p.x,p.y,p.z,target);

        if(i===selectedIndex) {

            ctx.beginPath();
            ctx.arc(q.x,q.y,15,0,Math.PI*2);

            ctx.strokeStyle="white";
            ctx.lineWidth=2;
            ctx.stroke();

        }

        ctx.beginPath();

        ctx.arc(
            q.x,q.y,
            Math.max(4,q.scale*1.5),
            0,Math.PI*2
        );

        ctx.fillStyle=d.color;
        ctx.shadowColor=d.color;
        ctx.shadowBlur=12;
        ctx.fill();
        ctx.shadowBlur=0;

        ctx.fillStyle="white";
        ctx.font="11px Arial";

        ctx.fillText(d.id,q.x+8,q.y-8);

    }

}

// ---------------- CONFLICT CHECK ----------------

function checkConflicts(positions) {

    let conflicts=[];

    for(let i=0;i<count;i++) {

        for(let j=i+1;j<count;j++) {

            const a=positions[i];
            const b=positions[j];

            const dx=a.x-b.x;
            const dy=a.y-b.y;
            const dz=Math.abs(a.z-b.z);

            const horizontal=Math.sqrt(dx*dx+dy*dy);

            if(horizontal<12 && dz<6) {

                conflicts.push({
                    a:drones[i].id,
                    b:drones[j].id,
                    distance:horizontal.toFixed(1)
                });

            }

        }

    }

    return conflicts;

}

// ---------------- PREDICTIVE SIMULATION ----------------
// Uses the same deterministic motion model at a future simulation time.
// This is a visual forecast exercise, not a real-world flight predictor.
function checkForecastConflicts(futurePositions) {
    const forecasts = [];

    for (let i = 0; i < count; i++) {
        for (let j = i + 1; j < count; j++) {
            const a = futurePositions[i];
            const b = futurePositions[j];
            const dx = a.x - b.x;
            const dy = a.y - b.y;
            const dz = Math.abs(a.z - b.z);
            const horizontal = Math.sqrt(dx * dx + dy * dy);

            let risk = null;
            if (horizontal < 12 && dz < 6) {
                risk = "HIGH";
            } else if (horizontal < 20 && dz < 10) {
                risk = "MEDIUM";
            }

            if (risk) {
                forecasts.push({
                    a: drones[i].id,
                    b: drones[j].id,
                    distance: horizontal.toFixed(1),
                    vertical: dz.toFixed(1),
                    risk: risk
                });
            }
        }
    }

    forecasts.sort((a, b) => {
        const rank = { HIGH: 0, MEDIUM: 1 };
        return rank[a.risk] - rank[b.risk] ||
            parseFloat(a.distance) - parseFloat(b.distance);
    });
    return forecasts;
}

function drawForecast(currentPositions, futurePositions, target) {
    if (!config.predictions) return;

    for (let i = 0; i < count; i++) {
        const current = project(
            currentPositions[i].x,
            currentPositions[i].y,
            currentPositions[i].z,
            target
        );
        const future = project(
            futurePositions[i].x,
            futurePositions[i].y,
            futurePositions[i].z,
            target
        );

        ctx.save();
        ctx.setLineDash([4, 5]);
        ctx.strokeStyle = "rgba(167,139,250,0.48)";
        ctx.lineWidth = 1.3;
        ctx.beginPath();
        ctx.moveTo(current.x, current.y);
        ctx.lineTo(future.x, future.y);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.beginPath();
        ctx.arc(future.x, future.y, i === selectedIndex ? 7 : 4, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(167,139,250,0.9)";
        ctx.fill();
        ctx.restore();
    }
}

let lastForecastUpdate = 0;
function updateForecastPanel(forecasts, now) {
    if (now - lastForecastUpdate < 500) return;
    lastForecastUpdate = now;

    document.getElementById("forecastHorizon").innerText =
        config.prediction_horizon + " s";

    const countElement = document.getElementById("futureAlertCount");
    const riskElement = document.getElementById("highestRisk");
    const listElement = document.getElementById("forecastList");

    if (!config.predictions) {
        countElement.innerText = "Off";
        riskElement.innerText = "Disabled";
        listElement.innerHTML = '<div class="safe">Future prediction display is turned off.</div>';
        return;
    }

    countElement.innerText = forecasts.length;
    riskElement.innerText = forecasts.length ? forecasts[0].risk : "None";

    if (forecasts.length === 0) {
        listElement.innerHTML = '<div class="safe">No future proximity flags in this simulated forecast.</div>';
        return;
    }

    listElement.innerHTML = forecasts.slice(0, 8).map(item => {
        const riskClass = item.risk === "HIGH" ? "risk-high" : "risk-medium";
        return `
            <div class="forecast-row">
                <strong>${item.a} and ${item.b}</strong><br>
                Forecast risk: <span class="${riskClass}">${item.risk}</span><br>
                Horizontal separation: ${item.distance} m · Vertical difference: ${item.vertical} m<br>
                <small style="color:#9eb4d0">Estimated at +${config.prediction_horizon} simulated seconds. Advisory display only.</small>
            </div>`;
    }).join("");
}

// ---------------- SIMULATED COORDINATION ENGINE ----------------

let messageLog = [];
let messageCount = 0;
let lastCoordinationUpdate = 0;
let lastServerSyncTime = 0;
let lastConflictSignature = "";

function addMessage(kind, source, destination, message) {
    const clock = new Date().toLocaleTimeString();
    messageLog.unshift({clock, kind, source, destination, message});
    messageLog = messageLog.slice(0, 7);
    messageCount++;
}

function updateCoordination(positions, conflicts, now) {
    if (now - lastCoordinationUpdate < 1400) return;
    lastCoordinationUpdate = now;

    // Simulated telemetry message from one drone to the command server.
    const senderIndex = Math.floor(messageCount % count);
    const sender = drones[senderIndex];
    const p = positions[senderIndex];

    addMessage(
        "TELEMETRY",
        sender.id,
        "SKYGUARD SERVER",
        "Position and status packet received (" +
        p.x.toFixed(1) + ", " + p.y.toFixed(1) + ", " +
        p.z.toFixed(1) + " m)."
    );

    // Simulated peer-to-peer status exchange with the next drone.
    if (count > 1) {
        const peerIndex = (senderIndex + 1) % count;
        addMessage(
            "PEER STATUS",
            sender.id,
            drones[peerIndex].id,
            "Status handshake acknowledged in simulation."
        );
    }

    const signature = conflicts
        .map(c => [c.a, c.b].sort().join("|"))
        .sort()
        .join(";");

    if (conflicts.length > 0 && signature !== lastConflictSignature) {
        conflicts.slice(0, 3).forEach(c => {
            addMessage(
                "CONFLICT FLAG",
                "COORDINATION ENGINE",
                c.a + " / " + c.b,
                "Potential proximity condition detected (" +
                c.distance + " m horizontal separation)."
            );
            addMessage(
                "ROUTE PROPOSAL",
                "SKYGUARD SERVER",
                c.a + " / " + c.b,
                "Alternative simulated path suggested for review; no path changed."
            );
        });
    } else if (conflicts.length === 0 && lastConflictSignature !== "") {
        addMessage(
            "STATUS",
            "COORDINATION ENGINE",
            "SKYGUARD SERVER",
            "No current proximity flags in the latest simulation frame."
        );
    }

    lastConflictSignature = signature;
    lastServerSyncTime = now;

    const feed = document.getElementById("messageFeed");
    feed.innerHTML = messageLog.map(m => `
        <div class="feed-row">
            <span class="feed-time">${m.clock}</span>
            <span class="feed-kind">${m.kind}</span><br>
            <strong>${m.source} → ${m.destination}</strong><br>
            ${m.message}
        </div>
    `).join("");

    document.getElementById("messageCount").innerText = messageCount;
    document.getElementById("serverSync").innerText = "Just now";
    document.getElementById("engineStatus").innerText =
        config.running ? "Monitoring" : "Paused";

    const routes = document.getElementById("routeSuggestions");
    if (conflicts.length === 0) {
        routes.innerHTML = '<div class="safe">No route suggestions required in the current simulated frame.</div>';
    } else {
        routes.innerHTML = conflicts.slice(0, 5).map(c => `
            <div class="route-row">
                <strong>${c.a} and ${c.b}</strong><br>
                Potential proximity condition: ${c.distance} m horizontal distance.<br>
                <span style="color:#fbbf24">Suggested action: review an alternative simulated path.</span>
                <br><small style="color:#9eb4d0">Advisory only — simulation does not alter either drone's path.</small>
            </div>
        `).join("");
    }
}

// ---------------- DASHBOARD UPDATE ----------------

let lastUpdate=0;

function updateDashboard(positions,conflicts) {

    const now=performance.now();

    if(now-lastUpdate<300) return;

    lastUpdate=now;

    let table="";
    let connected=0;
    let linkCount=0;

    for(let i=0;i<count;i++) {

        const p=positions[i];

        const signal=i%9===0?"Weak":"Connected";

        if(signal==="Connected") connected++;

        table+=`
        <tr>
            <td>${drones[i].id}</td>
            <td>${p.x.toFixed(1)}</td>
            <td>${p.y.toFixed(1)}</td>
            <td>${p.z.toFixed(1)} m</td>
            <td>${drones[i].battery}%</td>
            <td>${signal}</td>
        </tr>`;

    }

    linkCount=count+(count-1);

    document.getElementById("total").innerText=count;
    document.getElementById("connected").innerText=connected;
    document.getElementById("links").innerText=
        config.network?linkCount:0;

    document.getElementById("alerts").innerText=
        conflicts.length;

    document.getElementById("linkCount").innerText=
        config.network?linkCount:0;

    document.getElementById("networkStatus").innerText=
        config.network?"Active":"Hidden";

    document.getElementById("fleetTable").innerHTML=table;

    const p=positions[selectedIndex];
    const d=drones[selectedIndex];

    document.getElementById("droneName").innerText=d.id;
    document.getElementById("posX").innerText=p.x.toFixed(2)+" m";
    document.getElementById("posY").innerText=p.y.toFixed(2)+" m";
    document.getElementById("posZ").innerText=p.z.toFixed(2)+" m";
    document.getElementById("battery").innerText=d.battery+"%";

    document.getElementById("signal").innerText=
        selectedIndex%9===0?"Weak":"Connected";

    document.getElementById("camera").innerText=config.camera;

    let alertHTML="";

    if(conflicts.length===0) {

        alertHTML='<div class="safe">No potential proximity alerts.</div>';

    } else {

        conflicts.forEach(c=>{

            alertHTML+=`
            <div class="alert">
                ⚠️ ${c.a} and ${c.b}
                — ${c.distance} m horizontal distance
            </div>`;

        });

    }

    document.getElementById("alertList").innerHTML=alertHTML;

    document.getElementById("status").innerText=
        config.running
        ?"● LIVE SIMULATION | "+simulationTime.toFixed(1)+" seconds"
        :"● SIMULATION PAUSED";

}

// ---------------- ANIMATION ----------------

function animate(now) {

    const delta=Math.min((now-lastTime)/1000,0.05);

    lastTime=now;

    if(config.running) {
        simulationTime+=delta*config.speed;
    }

    const positions=[];

    for(let i=0;i<count;i++) {

        const p=position(i,simulationTime);

        positions.push(p);

        if(config.running && now-(drones[i].lastTrail||0)>100) {

            drones[i].history.push({...p});

            if(drones[i].history.length>35) {
                drones[i].history.shift();
            }

            drones[i].lastTrail=now;

        }

    }

    const target=positions[selectedIndex];
    const futurePositions = [];
    const futureTime = simulationTime + config.prediction_horizon * config.speed;

    for (let i = 0; i < count; i++) {
        futurePositions.push(position(i, futureTime));
    }
    const forecastConflicts = checkForecastConflicts(futurePositions);

    ctx.clearRect(
        0,0,
        canvas.clientWidth,
        canvas.clientHeight
    );

    drawGrid(target);
    drawZones(target);
    drawNetwork(positions,target);
    drawDrones(positions,target);
    drawForecast(positions, futurePositions, target);

    const conflicts=checkConflicts(positions);

    updateCoordination(positions, conflicts, now);
    updateDashboard(positions,conflicts);
    updateForecastPanel(forecastConflicts, now);

    requestAnimationFrame(animate);

}

// ---------------- MOUSE CONTROLS ----------------

canvas.addEventListener("pointerdown",e=>{

    dragging=true;
    lastX=e.clientX;
    lastY=e.clientY;

});

window.addEventListener("pointerup",()=>{
    dragging=false;
});

canvas.addEventListener("pointermove",e=>{

    if(!dragging) return;

    angle+=(e.clientX-lastX)*0.005;
    tilt+=(e.clientY-lastY)*0.005;

    tilt=Math.max(0.15,Math.min(1.4,tilt));

    lastX=e.clientX;
    lastY=e.clientY;

});

canvas.addEventListener("wheel",e=>{

    e.preventDefault();

    zoom*=e.deltaY<0?1.1:0.9;

    zoom=Math.max(0.5,Math.min(2.5,zoom));

},{passive:false});

// ---------------- START ----------------

requestAnimationFrame(animate);

</script>

</body>
</html>

"""

html = html.replace("__CONFIG__", json.dumps(config))

components.html(
    html,
    height=1900,
    scrolling=True
)