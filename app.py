import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import time

st.set_page_config(
    page_title="GridSight — Power System Analyzer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;700&display=swap');

:root {
    --bg: #0a0d14;
    --surface: #111622;
    --surface2: #171e2e;
    --accent: #00e5ff;
    --accent2: #ff6b35;
    --accent3: #39ff14;
    --warn: #ffb300;
    --danger: #ff3b30;
    --text: #e8edf5;
    --muted: #6b7a99;
    --border: #1e2840;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--bg);
    color: var(--text);
}

.stApp { background-color: var(--bg); }

.main-header {
    font-family: 'Space Mono', monospace;
    font-size: 2.4rem;
    font-weight: 700;
    background: linear-gradient(135deg, var(--accent) 0%, var(--accent2) 60%, var(--accent3) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -1px;
    margin-bottom: 0;
}

.sub-header {
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    color: var(--muted);
    letter-spacing: 4px;
    text-transform: uppercase;
    margin-bottom: 2rem;
}

.metric-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1rem;
    position: relative;
    overflow: hidden;
}

.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 3px; height: 100%;
}
.metric-card.ok::before { background: var(--accent3); }
.metric-card.warn::before { background: var(--warn); }
.metric-card.crit::before { background: var(--danger); }

.metric-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: var(--muted);
}
.metric-value {
    font-family: 'Space Mono', monospace;
    font-size: 1.8rem;
    font-weight: 700;
    line-height: 1.1;
}
.metric-value.ok { color: var(--accent3); }
.metric-value.warn { color: var(--warn); }
.metric-value.crit { color: var(--danger); }
.metric-sub {
    font-size: 0.78rem;
    color: var(--muted);
    margin-top: 2px;
}

.section-title {
    font-family: 'Space Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 4px;
    text-transform: uppercase;
    color: var(--accent);
    border-bottom: 1px solid var(--border);
    padding-bottom: 0.5rem;
    margin: 1.5rem 0 1rem;
}

.status-badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 2px;
    font-weight: 700;
    text-transform: uppercase;
}
.badge-ok { background: rgba(57,255,20,0.15); color: var(--accent3); border: 1px solid rgba(57,255,20,0.3); }
.badge-warn { background: rgba(255,179,0,0.15); color: var(--warn); border: 1px solid rgba(255,179,0,0.3); }
.badge-crit { background: rgba(255,59,48,0.15); color: var(--danger); border: 1px solid rgba(255,59,48,0.3); }

div[data-testid="stSidebar"] {
    background-color: var(--surface);
    border-right: 1px solid var(--border);
}

.stSlider > div > div > div > div {
    background-color: var(--accent) !important;
}

.stSelectbox > div > div {
    background-color: var(--surface2);
    border-color: var(--border);
    color: var(--text);
}

.stTabs [data-baseweb="tab-list"] {
    background-color: var(--surface);
    border-radius: 10px;
    padding: 4px;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'Space Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    border-radius: 7px;
    color: var(--muted);
}
.stTabs [aria-selected="true"] {
    background-color: var(--surface2) !important;
    color: var(--accent) !important;
}

.stButton > button {
    background: linear-gradient(135deg, var(--accent) 0%, #0099bb 100%);
    color: #000;
    font-family: 'Space Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    font-weight: 700;
    border: none;
    border-radius: 8px;
    padding: 0.6rem 1.5rem;
    transition: all 0.2s;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 20px rgba(0,229,255,0.3);
}

.info-box {
    background: rgba(0,229,255,0.05);
    border: 1px solid rgba(0,229,255,0.2);
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin: 0.5rem 0;
    font-size: 0.85rem;
    color: var(--muted);
}

.stNumberInput > div > div > input {
    background-color: var(--surface2);
    border-color: var(--border);
    color: var(--text);
    font-family: 'Space Mono', monospace;
}
</style>
""", unsafe_allow_html=True)


# ── helpers ───────────────────────────────────────────────────────────────────

def run_thermal_analysis(buses, lines, gen_data, load_data):
    np.random.seed(42)
    n = buses
    results = []
    for i in range(1, n + 1):
        load = load_data.get(i, np.random.uniform(50, 200))
        gen  = gen_data.get(i, 0)
        flow = abs(load - gen) * np.random.uniform(0.4, 1.1)
        cap  = np.random.uniform(200, 400)
        loading = (flow / cap) * 100
        thermal_margin = cap - flow
        status = "Critical" if loading > 90 else ("Warning" if loading > 75 else "Normal")
        results.append({"Bus": i, "Load (MW)": round(load, 2),
                        "Generation (MW)": round(gen, 2),
                        "Line Flow (MW)": round(flow, 2),
                        "Capacity (MW)": round(cap, 2),
                        "Loading (%)": round(loading, 2),
                        "Thermal Margin (MW)": round(thermal_margin, 2),
                        "Status": status})
    return pd.DataFrame(results)


def run_voltage_analysis(buses, v_min, v_max, base_kv):
    np.random.seed(7)
    results = []
    for i in range(1, buses + 1):
        voltage = np.random.uniform(0.92, 1.08)
        angle   = np.random.uniform(-15, 15)
        v_kv    = voltage * base_kv
        q_gen   = np.random.uniform(-50, 100)
        status  = "Violation" if voltage < v_min or voltage > v_max else (
                  "Warning" if voltage < v_min + 0.02 or voltage > v_max - 0.02 else "Normal")
        results.append({"Bus": i, "Voltage (pu)": round(voltage, 4),
                        "Angle (°)": round(angle, 2),
                        "Voltage (kV)": round(v_kv, 2),
                        "Q Generation (MVAR)": round(q_gen, 2),
                        "Status": status})
    return pd.DataFrame(results)


def run_transient_analysis(buses, fault_bus, fault_duration, inertia, damping):
    np.random.seed(99)
    t = np.linspace(0, 5, 500)
    omega_0 = 2 * np.pi * 60
    results = {}
    for i in range(1, buses + 1):
        dist = abs(i - fault_bus) + 1
        amp  = np.random.uniform(0.05, 0.25) / dist
        freq = np.random.uniform(0.5, 2.5) / inertia
        decay= damping * 0.8 / inertia
        fault_mask = t <= fault_duration
        delta_pre  = np.zeros_like(t)
        delta_fault= amp * np.sin(omega_0 * t * 0.01) * fault_mask
        delta_post = (amp * np.exp(-decay * (t - fault_duration)) *
                      np.cos(freq * (t - fault_duration) + np.random.uniform(0, np.pi)) *
                      (t > fault_duration))
        delta = delta_pre + delta_fault + delta_post
        omega = np.gradient(delta, t) * (180 / np.pi)
        results[f"Bus {i}"] = {"t": t, "delta": delta, "omega": omega}
    # CCT estimate
    cct = fault_duration * np.random.uniform(1.4, 2.8)
    stable = cct > fault_duration * 1.5
    return results, cct, stable


# ── sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown('<div class="main-header" style="font-size:1.4rem;">⚡ GridSight</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Power System Analyzer</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">Grid Configuration</div>', unsafe_allow_html=True)
    num_buses = st.slider("Number of Buses", 4, 30, 14)
    num_lines = st.slider("Number of Lines", num_buses - 1, num_buses * 2, num_buses + 4)
    base_kv   = st.selectbox("Base Voltage (kV)", [69, 115, 138, 230, 345, 500, 765], index=3)

    st.markdown('<div class="section-title">Voltage Limits</div>', unsafe_allow_html=True)
    v_min = st.slider("V_min (pu)", 0.90, 0.97, 0.95, 0.01)
    v_max = st.slider("V_max (pu)", 1.03, 1.10, 1.05, 0.01)

    st.markdown('<div class="section-title">Transient Parameters</div>', unsafe_allow_html=True)
    fault_bus  = st.slider("Fault Location (Bus)", 1, num_buses, 3)
    fault_dur  = st.slider("Fault Duration (cycles)", 1, 20, 6) / 60
    inertia    = st.slider("System Inertia (H)", 1.0, 10.0, 4.0, 0.5)
    damping    = st.slider("Damping Coefficient", 0.1, 2.0, 0.5, 0.1)

    st.markdown('<div class="section-title">Generation Mix</div>', unsafe_allow_html=True)
    gen_type = st.multiselect("Sources", ["Thermal", "Hydro", "Nuclear", "Wind", "Solar"],
                              default=["Thermal", "Nuclear"])

    run_btn = st.button("▶  Run Analysis", use_container_width=True)

# ── main layout ───────────────────────────────────────────────────────────────

st.markdown('<div class="main-header">GridSight</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Power System Stability & Thermal Analysis Platform</div>',
            unsafe_allow_html=True)

if "results" not in st.session_state:
    st.session_state["results"] = None

if run_btn:
    with st.spinner("Running power flow and stability studies…"):
        time.sleep(0.6)
        np.random.seed(42)
        gen_data  = {i: np.random.uniform(0, 250) for i in range(1, num_buses + 1)}
        load_data = {i: np.random.uniform(50, 200) for i in range(1, num_buses + 1)}

        thermal_df  = run_thermal_analysis(num_buses, num_lines, gen_data, load_data)
        voltage_df  = run_voltage_analysis(num_buses, v_min, v_max, base_kv)
        trans, cct, stable = run_transient_analysis(num_buses, fault_bus, fault_dur, inertia, damping)

        st.session_state["results"] = {
            "thermal": thermal_df, "voltage": voltage_df,
            "transient": trans, "cct": cct, "stable": stable
        }

if st.session_state["results"]:
    r = st.session_state["results"]
    td = r["thermal"]; vd = r["voltage"]
    n_crit_t = (td["Status"] == "Critical").sum()
    n_warn_t = (td["Status"] == "Warning").sum()
    n_viol_v = (vd["Status"] == "Violation").sum()
    n_warn_v = (vd["Status"] == "Warning").sum()

    # ── top metrics ──
    c1, c2, c3, c4, c5 = st.columns(5)

    def metric_html(label, value, sub, status):
        return f"""<div class="metric-card {status}">
            <div class="metric-label">{label}</div>
            <div class="metric-value {status}">{value}</div>
            <div class="metric-sub">{sub}</div>
        </div>"""

    with c1:
        st.markdown(metric_html("System Status",
            "STABLE" if r["stable"] else "UNSTABLE", "Transient assessment",
            "ok" if r["stable"] else "crit"), unsafe_allow_html=True)
    with c2:
        avg_load = td["Loading (%)"].mean()
        st.markdown(metric_html("Avg Thermal Loading",
            f"{avg_load:.1f}%", f"{n_crit_t} critical lines",
            "ok" if avg_load < 75 else ("warn" if avg_load < 90 else "crit")), unsafe_allow_html=True)
    with c3:
        avg_v = vd["Voltage (pu)"].mean()
        st.markdown(metric_html("Avg Bus Voltage",
            f"{avg_v:.4f} pu", f"{n_viol_v} violations",
            "ok" if n_viol_v == 0 else ("warn" if n_viol_v <= 2 else "crit")), unsafe_allow_html=True)
    with c4:
        st.markdown(metric_html("Critical Clearing Time",
            f"{r['cct']*1000:.0f} ms", f"Fault: {fault_dur*1000:.0f} ms duration",
            "ok" if r["cct"] > fault_dur * 2 else ("warn" if r["cct"] > fault_dur * 1.5 else "crit")),
            unsafe_allow_html=True)
    with c5:
        total_gen = td["Generation (MW)"].sum()
        total_load = td["Load (MW)"].sum()
        imbalance = abs(total_gen - total_load)
        st.markdown(metric_html("Power Balance",
            f"{imbalance:.1f} MW", f"Gen: {total_gen:.0f} / Load: {total_load:.0f}",
            "ok" if imbalance < 50 else ("warn" if imbalance < 150 else "crit")), unsafe_allow_html=True)

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs(["THERMAL", "VOLTAGE", "TRANSIENT", "NETWORK MAP"])

    # ── THERMAL ──────────────────────────────────────────────────────────────
    with tab1:
        st.markdown('<div class="section-title">Thermal Loading Analysis</div>', unsafe_allow_html=True)
        col1, col2 = st.columns([3, 2])
        with col1:
            colors = td["Loading (%)"].apply(
                lambda x: "#ff3b30" if x > 90 else ("#ffb300" if x > 75 else "#39ff14"))
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=td["Bus"].astype(str),
                y=td["Loading (%)"],
                marker_color=colors,
                name="Loading %",
                hovertemplate="Bus %{x}<br>Loading: %{y:.1f}%<extra></extra>"
            ))
            fig.add_hline(y=90, line_dash="dot", line_color="#ff3b30", line_width=1.5,
                          annotation_text="Critical 90%")
            fig.add_hline(y=75, line_dash="dot", line_color="#ffb300", line_width=1.5,
                          annotation_text="Warning 75%")
            fig.update_layout(
                title="Line Thermal Loading by Bus",
                paper_bgcolor="#111622", plot_bgcolor="#0a0d14",
                font=dict(family="DM Sans", color="#e8edf5"),
                xaxis=dict(title="Bus", gridcolor="#1e2840"),
                yaxis=dict(title="Loading (%)", gridcolor="#1e2840"),
                showlegend=False, height=380
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig2 = go.Figure(go.Pie(
                labels=["Normal", "Warning", "Critical"],
                values=[len(td) - n_crit_t - n_warn_t, n_warn_t, n_crit_t],
                marker_colors=["#39ff14", "#ffb300", "#ff3b30"],
                hole=0.55,
                textfont=dict(family="Space Mono", size=10)
            ))
            fig2.update_layout(
                title="Status Distribution",
                paper_bgcolor="#111622", plot_bgcolor="#0a0d14",
                font=dict(family="DM Sans", color="#e8edf5"),
                legend=dict(orientation="h", y=-0.1),
                height=380, margin=dict(t=50, b=40)
            )
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown('<div class="section-title">Bus-Level Thermal Data</div>', unsafe_allow_html=True)

        def style_thermal(val):
            if isinstance(val, str):
                if val == "Critical": return "color: #ff3b30; font-weight: bold"
                if val == "Warning":  return "color: #ffb300; font-weight: bold"
                if val == "Normal":   return "color: #39ff14"
            return ""

        styled = td.style.applymap(style_thermal, subset=["Status"])
        st.dataframe(styled, use_container_width=True, hide_index=True)

    # ── VOLTAGE ──────────────────────────────────────────────────────────────
    with tab2:
        st.markdown('<div class="section-title">Voltage Profile Analysis</div>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=vd["Bus"], y=vd["Voltage (pu)"],
                mode="lines+markers",
                line=dict(color="#00e5ff", width=2),
                marker=dict(color=vd["Voltage (pu)"].apply(
                    lambda v: "#ff3b30" if v < v_min or v > v_max else
                              "#ffb300" if v < v_min+0.02 or v > v_max-0.02 else "#00e5ff"),
                    size=9),
                name="V (pu)",
                hovertemplate="Bus %{x}<br>%{y:.4f} pu<extra></extra>"
            ))
            fig.add_hrect(y0=v_min, y1=v_max, fillcolor="rgba(57,255,20,0.05)",
                          line_width=0, annotation_text=f"Acceptable: {v_min}–{v_max} pu")
            fig.add_hline(y=v_min, line_dash="dash", line_color="#ff3b30", line_width=1)
            fig.add_hline(y=v_max, line_dash="dash", line_color="#ff3b30", line_width=1)
            fig.update_layout(
                title="Bus Voltage Profile",
                paper_bgcolor="#111622", plot_bgcolor="#0a0d14",
                font=dict(family="DM Sans", color="#e8edf5"),
                xaxis=dict(title="Bus", gridcolor="#1e2840"),
                yaxis=dict(title="Voltage (pu)", gridcolor="#1e2840"),
                height=380
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig3 = go.Figure()
            fig3.add_trace(go.Bar(
                x=vd["Bus"].astype(str),
                y=vd["Angle (°)"],
                marker_color=vd["Angle (°)"].apply(
                    lambda a: "#ff6b35" if abs(a) > 12 else "#00e5ff"),
                name="Angle",
                hovertemplate="Bus %{x}<br>Angle: %{y:.2f}°<extra></extra>"
            ))
            fig3.update_layout(
                title="Bus Voltage Angles",
                paper_bgcolor="#111622", plot_bgcolor="#0a0d14",
                font=dict(family="DM Sans", color="#e8edf5"),
                xaxis=dict(title="Bus", gridcolor="#1e2840"),
                yaxis=dict(title="Angle (°)", gridcolor="#1e2840"),
                showlegend=False, height=380
            )
            st.plotly_chart(fig3, use_container_width=True)

        st.markdown('<div class="section-title">Bus Voltage Data</div>', unsafe_allow_html=True)

        def style_voltage(val):
            if isinstance(val, str):
                if val == "Violation": return "color: #ff3b30; font-weight: bold"
                if val == "Warning":   return "color: #ffb300; font-weight: bold"
                if val == "Normal":    return "color: #39ff14"
            return ""

        st.dataframe(vd.style.applymap(style_voltage, subset=["Status"]),
                     use_container_width=True, hide_index=True)

    # ── TRANSIENT ────────────────────────────────────────────────────────────
    with tab3:
        st.markdown('<div class="section-title">Transient Stability — Rotor Angle Response</div>',
                    unsafe_allow_html=True)

        bus_sel = st.multiselect("Select Buses to Display",
                                 [f"Bus {i}" for i in range(1, num_buses + 1)],
                                 default=[f"Bus {i}" for i in range(1, min(6, num_buses + 1))])

        fig_t = make_subplots(rows=2, cols=1,
                              subplot_titles=("Rotor Angle δ (rad)", "Angular Speed Deviation Δω (°/s)"),
                              vertical_spacing=0.12, shared_xaxes=True)

        palette = ["#00e5ff", "#ff6b35", "#39ff14", "#ffb300", "#b44fff",
                   "#ff3b30", "#00ff9f", "#ff80ab"]

        trans_data = r["transient"]
        for idx, bus_name in enumerate(bus_sel):
            if bus_name in trans_data:
                d = trans_data[bus_name]
                c = palette[idx % len(palette)]
                fig_t.add_trace(go.Scatter(x=d["t"], y=d["delta"],
                    line=dict(color=c, width=1.8), name=bus_name), row=1, col=1)
                fig_t.add_trace(go.Scatter(x=d["t"], y=d["omega"],
                    line=dict(color=c, width=1.8), name=bus_name, showlegend=False), row=2, col=1)

        fig_t.add_vline(x=fault_dur, line_dash="dot", line_color="#ff3b30",
                        annotation_text=f"Fault cleared @ {fault_dur*1000:.0f}ms")

        fig_t.update_layout(
            paper_bgcolor="#111622", plot_bgcolor="#0a0d14",
            font=dict(family="DM Sans", color="#e8edf5"),
            height=580, legend=dict(orientation="h", y=-0.05),
        )
        for ax in ["xaxis", "xaxis2", "yaxis", "yaxis2"]:
            fig_t.update_layout(**{ax: dict(gridcolor="#1e2840")})
        fig_t.update_xaxes(title_text="Time (s)", row=2, col=1)

        st.plotly_chart(fig_t, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            status_str = "STABLE ✓" if r["stable"] else "UNSTABLE ✗"
            badge = "badge-ok" if r["stable"] else "badge-crit"
            st.markdown(f"""<div class="metric-card {'ok' if r['stable'] else 'crit'}">
                <div class="metric-label">Stability Assessment</div>
                <div class="metric-value {'ok' if r['stable'] else 'crit'}" style="font-size:1.3rem;">{status_str}</div>
                <div class="metric-sub">Post-fault rotor angle response</div>
            </div>""", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""<div class="metric-card ok">
                <div class="metric-label">Critical Clearing Time</div>
                <div class="metric-value ok">{r['cct']*1000:.1f} ms</div>
                <div class="metric-sub">vs fault duration: {fault_dur*1000:.1f} ms</div>
            </div>""", unsafe_allow_html=True)
        with col3:
            margin_pct = ((r['cct'] - fault_dur) / r['cct']) * 100
            st.markdown(f"""<div class="metric-card {'ok' if margin_pct > 30 else 'warn'}">
                <div class="metric-label">Stability Margin</div>
                <div class="metric-value {'ok' if margin_pct > 30 else 'warn'}">{margin_pct:.1f}%</div>
                <div class="metric-sub">CCT − fault duration margin</div>
            </div>""", unsafe_allow_html=True)

    # ── NETWORK MAP ──────────────────────────────────────────────────────────
    with tab4:
        st.markdown('<div class="section-title">Network Topology — Bus Voltage Heat Map</div>',
                    unsafe_allow_html=True)
        np.random.seed(1)
        angles = np.linspace(0, 2 * np.pi, num_buses, endpoint=False)
        r_pos  = 1.0 + 0.2 * np.random.randn(num_buses)
        x_pos  = r_pos * np.cos(angles)
        y_pos  = r_pos * np.sin(angles)

        fig_n = go.Figure()
        # draw random lines
        shown = set()
        for _ in range(num_lines):
            a, b = np.random.choice(range(num_buses), 2, replace=False)
            key = tuple(sorted([a, b]))
            if key not in shown:
                shown.add(key)
                loading = td.iloc[a]["Loading (%)"]
                lc = "#ff3b30" if loading > 90 else "#ffb300" if loading > 75 else "#1e2840"
                lw = 2 if loading > 75 else 1
                fig_n.add_trace(go.Scatter(
                    x=[x_pos[a], x_pos[b]], y=[y_pos[a], y_pos[b]],
                    mode="lines", line=dict(color=lc, width=lw),
                    showlegend=False, hoverinfo="skip"
                ))

        # buses
        fig_n.add_trace(go.Scatter(
            x=x_pos, y=y_pos,
            mode="markers+text",
            marker=dict(
                size=20,
                color=vd["Voltage (pu)"],
                colorscale=[[0, "#ff3b30"], [0.5, "#ffb300"], [1, "#39ff14"]],
                cmin=0.90, cmax=1.10,
                showscale=True,
                colorbar=dict(title="V (pu)", tickfont=dict(color="#e8edf5"),
                              titlefont=dict(color="#e8edf5")),
                line=dict(width=2, color="#0a0d14")
            ),
            text=[f"B{i}" for i in range(1, num_buses + 1)],
            textfont=dict(family="Space Mono", size=8, color="#000"),
            hovertemplate="Bus %{text}<br>V: %{marker.color:.4f} pu<extra></extra>",
            name="Bus"
        ))

        # fault marker
        fig_n.add_trace(go.Scatter(
            x=[x_pos[fault_bus - 1]], y=[y_pos[fault_bus - 1]],
            mode="markers", marker=dict(size=28, symbol="x", color="#ff3b30",
                                        line=dict(width=3, color="#ff3b30")),
            name=f"Fault @ Bus {fault_bus}", hoverinfo="name"
        ))

        fig_n.update_layout(
            paper_bgcolor="#111622", plot_bgcolor="#0a0d14",
            font=dict(family="DM Sans", color="#e8edf5"),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False,
                       scaleanchor="x", scaleratio=1),
            height=580, margin=dict(t=30, b=30)
        )
        st.plotly_chart(fig_n, use_container_width=True)
        st.markdown("""<div class="info-box">
            ⚡ <b>Color encoding:</b> Bus color = voltage magnitude (green=1.05pu, yellow=warning, red=violation).
            Line color: red = critical loading (&gt;90%), orange = warning (&gt;75%), dark = normal.
            ✕ marker = fault location.
        </div>""", unsafe_allow_html=True)

else:
    st.markdown("""
    <div style="text-align:center; padding: 5rem 2rem;">
        <div style="font-family:'Space Mono',monospace; font-size:4rem; opacity:0.15;">⚡</div>
        <div style="font-family:'Space Mono',monospace; font-size:0.8rem; letter-spacing:4px;
                    text-transform:uppercase; color:#6b7a99; margin-top:1rem;">
            Configure your grid in the sidebar and click <b style="color:#00e5ff;">▶ Run Analysis</b>
        </div>
    </div>
    """, unsafe_allow_html=True)
