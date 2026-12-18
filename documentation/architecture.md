# SKYGUARD – System Architecture

## 1. Overall Architecture

```text
             SKYGUARD PLATFORM
                    |
          ---------------------
          |                   |
   SKYGUARD CONTROL      SKYGUARD NODE
   (Software)            (Hardware)
          |                   |
   Python Dashboard      Arduino Uno
          |                   |
   Drone Monitoring      Sensor Monitoring
          |                   |
   Predictive Analysis   LCD + LED + Buzzer
          |
   Central Coordination
       (Simulation)
          |
   Drone-to-Drone
    Communication
       (Simulation)
```

## 2. SKYGUARD CONTROL

- Python
- Streamlit
- JavaScript
- Plotly
- Simulated drone fleet
- Predictive conflict detection
- Risk classification

## 3. SKYGUARD NODE

- Arduino Uno R3
- HC-SR04 ultrasonic sensor
- LCD 16×2
- Virtual joystick using potentiometers
- LED indicators
- Buzzer
- Push button

## 4. Communication Architecture

The prototype demonstrates simulated communication between drones and a central coordination system.

Hardware and software integration is a future development stage.

## 5. Development Status

- Software: V8
- Hardware: V5.0
- GitHub integration: Completed
- Physical drone integration: Future scope
```

