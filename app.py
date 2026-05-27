"""
Backhaul Optimization Dashboard
Interactive Supply Chain Cost & Sustainability Tool
Author: Vedant Nangare | MBA + MS Supply Chain, UT Dallas
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from data_generator import generate_shipment_data
from optimizer import run_backhaul_optimization, compute_summary, lane_analysis

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Backhaul Optimization Dashboard",
    page_icon="🚛",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {
        background: #1e2130;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        border-left: 4px solid #00c9a7;
    }
    .metric-value { font-size: 2rem; font-weight: 700; color: #00c9a7; }
    .metric-label { font-size: 0.85rem; color: #aaa; margin-top: 4px; }
    .savings-card { border-left: 4px solid #f6c90e; }
    .savings-value { font-size: 2rem; font-weight: 700; color: #f6c90e; }
    .co2-card { border-left: 4px solid #3dd68c; }
    .co2-value { font-size: 2rem; font-weight: 700; color: #3dd68c; }
    .header-tag {
        background: linear-gradient(90deg, #00c9a7, #0072ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.2rem;
        font-weight: 800;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SIDEBAR CONTROLS
# ─────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/color/96/truck.png", width=60)
    st.title("⚙️ Simulation Controls")
    st.markdown("Adjust parameters to model different fleet scenarios.")

    n_shipments = st.slider("Number of Shipments", 100, 1000, 500, step=50)
    empty_rate = st.slider("Empty Return Rate (%)", 10, 45, 29,
                           help="Industry avg: 16–29% (ATRI 2024)")
    cost_per_empty_mile = st.slider("Cost per Empty Mile ($)", 1.20, 2.50, 1.69, step=0.01,
                                    help="ATRI benchmark: $1.69/mile")
    seed = st.number_input("Random Seed (reproducibility)", value=42, step=1)

    st.markdown("---")
    st.caption("📊 Data: Simulated based on ATRI 2024 Operational Benchmarks & BTS FAF5 Regional Freight Flows")
    st.caption("👤 Built by Vedant Nangare | UT Dallas")

# ─────────────────────────────────────────────
# GENERATE & OPTIMIZE DATA
# ─────────────────────────────────────────────
@st.cache_data
def load_and_optimize(n, empty_pct, cost_mile, seed_val):
    df = generate_shipment_data(n, seed=int(seed_val))
    # Apply custom empty rate by randomly flipping some return statuses
    np.random.seed(int(seed_val))
    mask = np.random.random(len(df)) < (empty_pct / 100)
    df["Return_Status"] = ["Empty" if m else "Loaded" for m in mask]
    df["Empty_Miles"] = df.apply(
        lambda r: r["Distance_Miles"] if r["Return_Status"] == "Empty" else 0, axis=1)
    df["Empty_Trip_Cost_USD"] = round(df["Empty_Miles"] * cost_mile, 2)
    df["Total_Trip_Cost_USD"] = round(df["Outbound_Cost_USD"] + df["Empty_Trip_Cost_USD"], 2)
    df["Empty_CO2_tons"] = round(df["Empty_Miles"] * 0.000161, 4)
    df_opt = run_backhaul_optimization(df)
    summary = compute_summary(df_opt)
    lanes = lane_analysis(df)
    return df_opt, summary, lanes

import numpy as np
df_opt, summary, lanes = load_and_optimize(n_shipments, empty_rate, cost_per_empty_mile, seed)

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown('<p class="header-tag">🚛 Backhaul Optimization Dashboard</p>', unsafe_allow_html=True)
st.markdown("**US Freight Simulation | Cost Reduction & Sustainability Analysis**")
st.markdown("---")

# ─────────────────────────────────────────────
# KPI CARDS — ROW 1
# ─────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{summary['total_empty_trips']}</div>
        <div class="metric-label">Empty Return Trips</div>
    </div>""", unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{summary['trips_matched']}</div>
        <div class="metric-label">Backhaul Matches Found</div>
    </div>""", unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="metric-card savings-card">
        <div class="savings-value">${summary['total_savings_usd']:,.0f}</div>
        <div class="metric-label">Total Cost Saved</div>
    </div>""", unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="metric-card co2-card">
        <div class="co2-value">{summary['co2_saved_tons']:,.2f}</div>
        <div class="metric-label">Metric Tons CO₂ Avoided</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# KPI CARDS — ROW 2
# ─────────────────────────────────────────────
c5, c6, c7, c8 = st.columns(4)

with c5:
    st.metric("Match Rate", f"{summary['match_rate_pct']}%",
              help="% of empty trips successfully matched with a backhaul load")
with c6:
    st.metric("Empty Miles Recovered", f"{summary['miles_recovered']:,.0f} mi",
              help="Miles converted from deadhead to revenue-generating")
with c7:
    st.metric("Savings %", f"{summary['savings_pct']}%",
              delta=f"of ${summary['total_waste_cost']:,.0f} total waste")
with c8:
    st.metric("Remaining Waste Cost", f"${summary['remaining_cost_usd']:,.0f}",
              delta=f"-${summary['total_savings_usd']:,.0f} recovered", delta_color="inverse")

st.markdown("---")

# ─────────────────────────────────────────────
# CHARTS — ROW 1
# ─────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("📦 Return Trip Status Breakdown")
    status_counts = df_opt["Optimized_Return_Status"].value_counts().reset_index()
    status_counts.columns = ["Status", "Count"]
    fig_pie = px.pie(
        status_counts, names="Status", values="Count",
        color_discrete_sequence=["#00c9a7", "#0072ff", "#f6c90e"],
        hole=0.45,
    )
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    fig_pie.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                          font_color='white', showlegend=False)
    st.plotly_chart(fig_pie, use_container_width=True)

with col2:
    st.subheader("💰 Cost: Before vs After Optimization")
    before_after = pd.DataFrame({
        "Scenario": ["Before Optimization", "After Optimization"],
        "Empty Trip Cost ($)": [summary["total_waste_cost"], summary["remaining_cost_usd"]],
    })
    fig_bar = px.bar(
        before_after, x="Scenario", y="Empty Trip Cost ($)",
        color="Scenario",
        color_discrete_sequence=["#e74c3c", "#00c9a7"],
        text_auto=True,
    )
    fig_bar.update_traces(texttemplate='$%{y:,.0f}', textposition='outside')
    fig_bar.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                          font_color='white', showlegend=False, yaxis_title="Cost (USD)")
    st.plotly_chart(fig_bar, use_container_width=True)

# ─────────────────────────────────────────────
# CHARTS — ROW 2
# ─────────────────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.subheader("🛣️ Empty Miles by Freight Type")
    freight_waste = df_opt.groupby("Freight_Type")["Empty_Miles"].sum().reset_index()
    freight_waste = freight_waste.sort_values("Empty_Miles", ascending=True)
    fig_h = px.bar(
        freight_waste, x="Empty_Miles", y="Freight_Type", orientation="h",
        color="Empty_Miles",
        color_continuous_scale=["#0072ff", "#f6c90e", "#e74c3c"],
    )
    fig_h.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white', coloraxis_showscale=False)
    st.plotly_chart(fig_h, use_container_width=True)

with col4:
    st.subheader("🌿 CO₂ Savings by Quarter")
    quarterly = df_opt.groupby("Quarter").agg(
        CO2_Saved=("CO2_Saved_tons", "sum"),
        Total_Empty_CO2=("Empty_CO2_tons", "sum"),
    ).reset_index()
    fig_line = go.Figure()
    fig_line.add_trace(go.Bar(name="Total Empty CO₂", x=quarterly["Quarter"],
                              y=quarterly["Total_Empty_CO2"], marker_color="#e74c3c"))
    fig_line.add_trace(go.Bar(name="CO₂ Saved", x=quarterly["Quarter"],
                              y=quarterly["CO2_Saved"], marker_color="#3dd68c"))
    fig_line.update_layout(
        barmode="overlay", paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)', font_color='white',
        yaxis_title="Metric Tons CO₂",
    )
    st.plotly_chart(fig_line, use_container_width=True)

st.markdown("---")

# ─────────────────────────────────────────────
# WORST PERFORMING LANES TABLE
# ─────────────────────────────────────────────
st.subheader("🔴 Top 10 Worst Performing Lanes (Highest Deadhead Cost)")
st.caption("Focus backhaul efforts here first — biggest ROI")

top_lanes = lanes.head(10)[["Origin", "Destination", "Total_Shipments",
                             "Empty_Trips", "Empty_Rate_Pct",
                             "Total_Empty_Miles", "Total_Waste_Cost"]]
top_lanes.columns = ["Origin", "Destination", "Shipments", "Empty Trips",
                     "Empty Rate %", "Empty Miles", "Wasted Cost ($)"]

st.dataframe(
    top_lanes.style.format({
        "Wasted Cost ($)": "${:,.2f}",
        "Empty Miles": "{:,.0f}",
        "Empty Rate %": "{:.1f}%",
    }).background_gradient(subset=["Wasted Cost ($)"], cmap="Reds"),
    use_container_width=True,
    hide_index=True,
)

st.markdown("---")

# ─────────────────────────────────────────────
# SHIPMENT-LEVEL DATA TABLE
# ─────────────────────────────────────────────
with st.expander("📋 View Full Shipment Dataset"):
    display_cols = ["Shipment_ID", "Origin", "Destination", "Distance_Miles",
                    "Freight_Type", "Return_Status", "Empty_Miles",
                    "Empty_Trip_Cost_USD", "Backhaul_Match",
                    "Savings_USD", "CO2_Saved_tons"]
    st.dataframe(df_opt[display_cols], use_container_width=True, hide_index=True)
    csv = df_opt.to_csv(index=False)
    st.download_button("⬇️ Download Full Dataset (CSV)", csv,
                       "backhaul_optimization_results.csv", "text/csv")

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.caption("📊 Simulation based on ATRI 2024 Cost Benchmarks | BTS FAF5 Regional Freight Flows | EPA Truck Emission Factors")
st.caption("🎓 Vedant Nangare | MBA + MS Supply Chain Management (STEM) | UT Dallas Jindal School of Management")
