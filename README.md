# ⚡ GridSight — Power System Stability Analyzer

A Streamlit-based desktop application for analyzing power grids across three core stability domains: **thermal loading**, **voltage profile**, and **transient stability**. Designed for power engineers, grid operators, and researchers who need fast, visual insight into system health.

---

## Features

### 🌡️ Thermal Analysis
- Per-bus line loading as a percentage of rated capacity
- Visual bar chart with color-coded severity (normal / warning / critical)
- Status distribution donut chart
- Full tabular output with load, generation, line flow, capacity, and thermal margin

### 🔋 Voltage Analysis
- Per-unit voltage profile across all buses with configurable limits
- Voltage angle (δ) bar chart per bus
- Violation detection with color-coded status (Normal / Warning / Violation)
- Reactive power generation per bus (MVAR)

### ⚡ Transient Stability
- Rotor angle δ(t) and angular speed deviation Δω(t) time-domain plots
- Selectable buses for comparison
- Fault clearance time marker on plots
- Critical Clearing Time (CCT) estimation
- Stability margin calculation as percentage

### 🗺️ Network Map
- Interactive bus-and-line topology diagram
- Buses heat-mapped by voltage magnitude (green = nominal, red = violation)
- Lines color-coded by thermal loading severity
- Fault location marker overlay

### 📊 System Dashboard
Five real-time summary cards at the top of every run:
- Overall stability status (STABLE / UNSTABLE)
- Average thermal loading with critical line count
- Average bus voltage with violation count
- Critical Clearing Time vs. fault duration
- Generation/load power balance

---

## Installation

**Requirements:** Python 3.9 or higher

```bash
# 1. Clone or download the project
git clone https://github.com/your-org/gridsight.git
cd gridsight

# 2. (Recommended) Create a virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
.venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the app
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`.

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `streamlit` | ≥ 1.32 | UI framework |
| `numpy` | ≥ 1.24 | Numerical computation |
| `pandas` | ≥ 2.0 | Data tables |
| `plotly` | ≥ 5.18 | Interactive charts |
| `scipy` | ≥ 1.11 | Signal processing (optional extensions) |

---

## Usage

### Sidebar Controls

**Grid Configuration**
| Parameter | Range | Description |
|-----------|-------|-------------|
| Number of Buses | 4 – 30 | Total buses in the network |
| Number of Lines | n-1 – 2n | Transmission line count |
| Base Voltage | 69 – 765 kV | System base voltage |

**Voltage Limits**
| Parameter | Default | Description |
|-----------|---------|-------------|
| V_min | 0.95 pu | Lower voltage limit |
| V_max | 1.05 pu | Upper voltage limit |

**Transient Parameters**
| Parameter | Default | Description |
|-----------|---------|-------------|
| Fault Location | Bus 3 | Bus where three-phase fault is applied |
| Fault Duration | 6 cycles (100 ms) | Duration before fault is cleared |
| System Inertia H | 4.0 s | Aggregate machine inertia constant |
| Damping Coefficient | 0.5 | System damping factor |

**Generation Mix** — Select active source types: Thermal, Hydro, Nuclear, Wind, Solar.

Click **▶ Run Analysis** to execute all three studies simultaneously.

---

## Status Thresholds

### Thermal Loading
| Status | Condition |
|--------|-----------|
| 🟢 Normal | Loading < 75% |
| 🟡 Warning | 75% ≤ Loading < 90% |
| 🔴 Critical | Loading ≥ 90% |

### Voltage
| Status | Condition |
|--------|-----------|
| 🟢 Normal | V within [V_min + 0.02, V_max − 0.02] |
| 🟡 Warning | V within [V_min, V_min + 0.02] or [V_max − 0.02, V_max] |
| 🔴 Violation | V < V_min or V > V_max |

### Transient Stability
| Status | Condition |
|--------|-----------|
| ✅ Stable | CCT > fault duration × 1.5 |
| ❌ Unstable | CCT ≤ fault duration × 1.5 |

---

## Extending with a Real Power Flow Solver

The three simulation functions are designed to be drop-in replaceable. Swap them for a real solver such as [pandapower](https://www.pandapower.org/) or [PyPSA](https://pypsa.org/):

```python
# Current stub — replace with actual solver
def run_thermal_analysis(buses, lines, gen_data, load_data):
    ...

# Example replacement using pandapower
import pandapower as pp

def run_thermal_analysis(net):
    pp.runpp(net)
    results = net.res_line[["p_from_mw", "loading_percent"]].copy()
    ...
    return results
```

Similarly for voltage (`net.res_bus`) and transient stability (use `pandapower.timeseries` or an external dynamic simulator like [PSAT](http://faraday1.ucd.ie/psat.html) or [PowerWorld](https://www.powerworld.com/)).

---

## Project Structure

```
gridsight/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## Roadmap

- [ ] Import network topology from PSS/E `.raw` or pandapower JSON
- [ ] N-1 contingency analysis across all lines
- [ ] Export analysis reports to PDF
- [ ] Real-time data feed via SCADA/PMU integration
- [ ] Optimal Power Flow (OPF) with cost minimization
- [ ] Time-series load profiles for multi-period simulation

---

## License

MIT License — free to use, modify, and distribute.

---

> Built with [Streamlit](https://streamlit.io) · Visualized with [Plotly](https://plotly.com)
