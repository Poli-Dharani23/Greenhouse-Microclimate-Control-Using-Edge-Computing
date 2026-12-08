# 🌱 Greenhouse Microclimate Control Using Edge Computing
### Academic Case Study in IoT, Edge Analytics, and Real-Time Control
**B.Tech Computer Science & Engineering (AI & ML / IoT Focus)**

---

## 1. Problem Statement
Commercial and research greenhouses demand uninterrupted microclimate regulation across four primary physiological variables:
- **Air Temperature** (18°C – 30°C optimal)
- **Relative Humidity** (40% – 70% optimal)
- **Soil Volumetric Moisture** (40% – 70% optimal)
- **Photosynthetic Light Intensity** (300 – 800 lux optimal)

In conventional pure-cloud architectures, every raw reading from high-frequency sensor streams is transmitted across wide-area networks (WAN) directly to cloud databases. This creates:
1. **Network Congestion & High Bandwidth Costs**: Transmitting redundant, noisy raw readings consumes bandwidth and increases cloud ingestion charges.
2. **Control Latency & Actuation Delays**: Network round-trip times (RTT 80ms–200ms) or connectivity outages risk plant stress (e.g., heat burns or root drought) before actuation commands return.
3. **Sensor Noise Propagation**: Raw sensor streams contain electrical noise and physical impulse glitches that trigger false-positive actuator cycling if not filtered locally.

---

## 2. Objective & Edge Computing Solution
This project implements a **Three-Tier Edge-to-Cloud Microclimate Architecture**:
1. **Device Layer**: Continuous software simulation of multi-parameter environmental dynamics with thermal inertia, diurnal solar fluctuation, and noise injection.
2. **Edge Computing Layer**: Local microcontroller / single-board computer layer that:
   - Validates data against physical environmental limits (rejecting out-of-range sensor glitches).
   - Filters noise using a sliding **5-Sample Median Filter** ($O(1)$ window sorting) to eliminate impulse spikes without lagging actual thermal shifts.
   - Evaluates rule-based control thresholds with sub-millisecond local latency ($<0.4\text{ ms}$).
   - Dispatches immediate local commands to **Virtual Actuators** (Ventilation Fan, Irrigation Pump, Grow Light, Humidifier).
   - Performs **Data Reduction**: Filters out steady-state redundant readings and only transmits critical threshold violations, actuator state changes, and periodic summaries (every 10s) to the cloud.
3. **Cloud Layer**: Simulated cloud database in **SQLite** storing filtered telemetry (`sensor_data`), safety warnings (`alerts`), and actuator state history (`control_events`).
4. **Presentation Layer**: Real-time academic dashboard with interactive 4-parameter Chart.js streams, dynamic reduction metrics, scenario stressors, and live pipeline monitors.

---

## 3. System Architecture Diagram

```
┌──────────────────────────────────────────────┐
│        DEVICE LAYER (Simulated Sensors)       │
│  Temperature · Humidity · Soil · Light Lux    │
│            (Generated every 2s)              │
└──────────────────────┬───────────────────────┘
                       │ Raw Telemetry Stream
                       ▼
┌──────────────────────────────────────────────┐
│             EDGE COMPUTING LAYER             │
│  1. Physical Bounds Validation               │
│  2. 5-Sample Median Noise Filter             │
│  3. Rule-Based Threshold Evaluation          │
│  4. Local Actuator Dispatch (Latency <0.4ms) │
│  5. Data Reduction & Cloud Transmission Gate │
└──────────────┬──────────────────────┬────────┘
               │                      │ Filtered Data & Alerts
               │ Local Trigger        │ (Only stored when needed)
               ▼                      ▼
┌───────────────────────────┐  ┌───────────────────────────────┐
│     VIRTUAL ACTUATORS     │  │       CLOUD DATABASE           │
│  • Ventilation (OFF/ON/HI)│  │          (SQLite)             │
│  • Irrigation (OFF/ON/HI) │  │  • sensor_data (Filtered)      │
│  • Grow Light (OFF/ON)    │  │  • alerts                     │
│  • Humidifier (OFF/ON)    │  │  • control_events             │
└───────────────────────────┘  └──────────────┬────────────────┘
                                              │
                                              ▼
                               ┌───────────────────────────────┐
                               │     REAL-TIME WEB DASHBOARD   │
                               │  Chart.js · Controls · Logs   │
                               └───────────────────────────────┘
```

---

## 4. Control Rules & Actuation Logic

| Parameter | Threshold Condition | Triggered Actuator | Escalated Action |
| :--- | :--- | :--- | :--- |
| **Temperature** | $> 30.0^\circ\text{C}$ | Ventilation Fan $\rightarrow$ **ON** | $> 35.0^\circ\text{C} \rightarrow$ Ventilation **HIGH** |
| **Relative Humidity** | $> 70.0\%$ | Ventilation Fan $\rightarrow$ **ON** | Exhaust moist air to prevent fungal spore germination |
| **Soil Moisture** | $< 40.0\%$ | Irrigation Pump $\rightarrow$ **ON** | $< 25.0\% \rightarrow$ Irrigation **HIGH** |
| **Light Intensity** | $< 300\text{ lux}$ | Supplementary Grow Light $\rightarrow$ **ON** | Photosynthetic active radiation compensation |
| **All Normal** | Balanced | All Actuators $\rightarrow$ **OFF / STANDBY** | Status: **STABLE** |

---

## 5. Mathematical Formulations

### A. 5-Sample Median Filter
For sample index $k$ and window size $N = 5$:
$$W_k = [x_{k-4}, x_{k-3}, x_{k-2}, x_{k-1}, x_k]$$
$$\tilde{x}_k = \text{median}(W_k) = \text{sort}(W_k)[2]$$

### B. Dynamic Cloud Data Reduction Ratio
$$\text{Data Reduction (\%)} = \left(\frac{\text{Raw Readings Generated} - \text{Cloud Readings Stored}}{\text{Raw Readings Generated}}\right) \times 100$$
*Calculated dynamically at runtime from actual transmission counters.*

---

## 6. How to Run on Windows (VS Code)

### Prerequisites
- Python 3.8+ installed ([python.org](https://www.python.org/downloads/))
- VS Code (optional but recommended)

### Step-by-Step Terminal Commands (Windows Command Prompt or PowerShell)

```cmd
:: 1. Navigate into project folder
cd greenhouse-microclimate

:: 2. Create virtual environment
python -m venv venv

:: 3. Activate virtual environment
venv\Scripts\activate

:: 4. Install dependencies
pip install -r requirements.txt

:: 5. Run Flask application
python app.py
```

### Accessing the Web Dashboard
Open your browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 7. Interactive Features & Demo Scenarios
1. **Start / Pause / Stop / Reset**: Complete interactive control over the background simulator.
2. **Abnormal Condition Simulation**:
   - `High Temperature`: Gradually ramps temperature up ($28^\circ\text{C} \rightarrow 30^\circ\text{C} \rightarrow 32^\circ\text{C} \rightarrow 35^\circ\text{C}$).
   - `Low Soil Moisture`: Simulates gradual evapotranspiration drought ($55\% \rightarrow 45\% \rightarrow 35\% \rightarrow 25\%$).
   - `High Humidity`: Induces excess humidity ($60\% \rightarrow 82\%$).
   - `Low Light`: Simulates heavy cloud cover ($650\text{ lux} \rightarrow 170\text{ lux}$).
   - `Random Stress`: Mixed environmental variations.
3. **🎬 Run Demo Scenario**: An automated 8-stage sequence testing all safety thresholds and actuators from baseline to critical stress back to equilibrium.
4. **SQLite Cloud Inspector**: Real-time table queries showing that steady-state raw telemetry is discarded, saving up to $70\%-80\%$ bandwidth!
