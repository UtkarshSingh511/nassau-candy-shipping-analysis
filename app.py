"""
Nassau Candy Distributor — Factory-to-Customer Shipping Route Efficiency Analysis
Streamlit Dashboard Application
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
import os
warnings.filterwarnings("ignore")

# Resolve CSV path relative to this script file (works locally & on Streamlit Cloud)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "Nassau Candy Distributor.csv")

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Nassau Candy — Shipping Route Efficiency",
    page_icon="🍬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1a1a2e;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.0rem;
        color: #555;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 1.2rem;
        color: white;
        text-align: center;
    }
    .kpi-value {
        font-size: 2.0rem;
        font-weight: 700;
    }
    .kpi-label {
        font-size: 0.85rem;
        opacity: 0.9;
    }
    .section-title {
        font-size: 1.3rem;
        font-weight: 600;
        color: #1a1a2e;
        border-left: 4px solid #667eea;
        padding-left: 0.6rem;
        margin: 1.5rem 0 1rem 0;
    }
    div[data-testid="stMetricValue"] { font-size: 1.8rem !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# FACTORY & PRODUCT MAPPINGS
# ─────────────────────────────────────────────
FACTORY_COORDS = {
    "Lot's O' Nuts":     {"lat": 32.881893, "lon": -111.768036, "state": "Arizona"},
    "Wicked Choccy's":  {"lat": 32.076176, "lon": -81.088371,  "state": "Georgia"},
    "Sugar Shack":       {"lat": 48.11914,  "lon": -96.18115,   "state": "Minnesota"},
    "Secret Factory":    {"lat": 41.446333, "lon": -90.565487,  "state": "Illinois"},
    "The Other Factory": {"lat": 35.1175,   "lon": -89.971107,  "state": "Tennessee"},
}

PRODUCT_FACTORY = {
    "Wonka Bar - Nutty Crunch Surprise":    "Lot's O' Nuts",
    "Wonka Bar - Fudge Mallows":            "Lot's O' Nuts",
    "Wonka Bar -Scrumdiddlyumptious":       "Lot's O' Nuts",
    "Wonka Bar - Milk Chocolate":           "Wicked Choccy's",
    "Wonka Bar - Triple Dazzle Caramel":    "Wicked Choccy's",
    "Laffy Taffy":                          "Sugar Shack",
    "SweeTARTS":                            "Sugar Shack",
    "Nerds":                                "Sugar Shack",
    "Fun Dip":                              "Sugar Shack",
    "Fizzy Lifting Drinks":                 "Sugar Shack",
    "Everlasting Gobstopper":               "Secret Factory",
    "Lickable Wallpaper":                   "Secret Factory",
    "Wonka Gum":                            "Secret Factory",
    "Hair Toffee":                          "The Other Factory",
    "Kazookles":                            "The Other Factory",
}

# ─────────────────────────────────────────────
# DATA LOADING & CLEANING
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv(CSV_PATH)

    # --- parse dates (handle dd-mm-yyyy or mm/dd/yyyy) ---
    for col in ["Order Date", "Ship Date"]:
        df[col] = pd.to_datetime(df[col], dayfirst=True, errors="coerce")

    # --- drop rows with unparseable dates ---
    df = df.dropna(subset=["Order Date", "Ship Date"])

    # --- shipping lead time ---
    df["Lead Time (Days)"] = (df["Ship Date"] - df["Order Date"]).dt.days

    # --- remove invalid / negative lead times ---
    df = df[df["Lead Time (Days)"] >= 0]

    # --- map factory ---
    df["Factory"] = df["Product Name"].map(PRODUCT_FACTORY)
    df = df.dropna(subset=["Factory"])

    # --- add factory lat/lon ---
    df["Factory Lat"] = df["Factory"].map(lambda f: FACTORY_COORDS[f]["lat"])
    df["Factory Lon"] = df["Factory"].map(lambda f: FACTORY_COORDS[f]["lon"])

    # --- route label ---
    df["Route"] = df["Factory"] + " → " + df["State/Province"]

    # --- standardize text columns ---
    df["Ship Mode"]     = df["Ship Mode"].str.strip()
    df["Region"]        = df["Region"].str.strip()
    df["State/Province"] = df["State/Province"].str.strip()

    # --- delay flag: lead time > 75th pct ---
    threshold = df["Lead Time (Days)"].quantile(0.75)
    df["Is Delayed"] = df["Lead Time (Days)"] > threshold

    # --- efficiency score (0-100, lower lead time = higher score) ---
    min_lt = df["Lead Time (Days)"].min()
    max_lt = df["Lead Time (Days)"].max()
    df["Efficiency Score"] = 100 - (
        (df["Lead Time (Days)"] - min_lt) / (max_lt - min_lt + 1e-9) * 100
    )

    return df, threshold


df, delay_threshold = load_data()

# ─────────────────────────────────────────────
# SIDEBAR — FILTERS
# ─────────────────────────────────────────────
st.sidebar.image(
    "https://upload.wikimedia.org/wikipedia/commons/thumb/5/55/Nassau_Candy_logo.svg/320px-Nassau_Candy_logo.svg.png",
    use_container_width=True,
)
st.sidebar.title("🍬 Filter Controls")

# Date range
min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()
date_range = st.sidebar.date_input(
    "Order Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

# Region selector
all_regions = sorted(df["Region"].dropna().unique())
sel_regions = st.sidebar.multiselect("Region", all_regions, default=all_regions)

# State selector
all_states = sorted(df["State/Province"].dropna().unique())
sel_states = st.sidebar.multiselect("State / Province", all_states, default=all_states)

# Ship mode
all_modes = sorted(df["Ship Mode"].dropna().unique())
sel_modes = st.sidebar.multiselect("Ship Mode", all_modes, default=all_modes)

# Factory
all_factories = sorted(df["Factory"].dropna().unique())
sel_factories = st.sidebar.multiselect("Factory", all_factories, default=all_factories)

# Lead-time threshold slider
lt_threshold = st.sidebar.slider(
    "Delay Threshold (days)",
    min_value=int(df["Lead Time (Days)"].min()),
    max_value=int(df["Lead Time (Days)"].max()),
    value=int(delay_threshold),
    help="Shipments with lead time > this value are classified as 'delayed'.",
)

# ─────────────────────────────────────────────
# APPLY FILTERS
# ─────────────────────────────────────────────
if len(date_range) == 2:
    start_dt = pd.Timestamp(date_range[0])
    end_dt   = pd.Timestamp(date_range[1])
else:
    start_dt = pd.Timestamp(min_date)
    end_dt   = pd.Timestamp(max_date)

mask = (
    df["Order Date"].between(start_dt, end_dt) &
    df["Region"].isin(sel_regions) &
    df["State/Province"].isin(sel_states) &
    df["Ship Mode"].isin(sel_modes) &
    df["Factory"].isin(sel_factories)
)
fdf = df[mask].copy()
fdf["Is Delayed"] = fdf["Lead Time (Days)"] > lt_threshold

if fdf.empty:
    st.warning("⚠️ No data matches the current filters. Please adjust your selections.")
    st.stop()

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown('<div class="main-header">🍬 Nassau Candy — Shipping Route Efficiency Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Factory-to-Customer logistics intelligence | Data-driven route optimization</div>', unsafe_allow_html=True)
st.divider()

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Route Overview",
    "🗺️ Geographic Map",
    "🚚 Ship Mode Analysis",
    "🔍 Route Drill-Down",
    "📋 Raw Data",
])

# ══════════════════════════════════════════════
# TAB 1 — ROUTE EFFICIENCY OVERVIEW
# ══════════════════════════════════════════════
with tab1:
    st.markdown('<div class="section-title">Key Performance Indicators</div>', unsafe_allow_html=True)

    total_orders    = fdf["Order ID"].nunique()
    avg_lead_time   = fdf["Lead Time (Days)"].mean()
    delay_pct       = fdf["Is Delayed"].mean() * 100
    total_routes    = fdf["Route"].nunique()
    total_sales     = fdf["Sales"].sum()
    avg_efficiency  = fdf["Efficiency Score"].mean()

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.metric("📦 Total Orders",       f"{total_orders:,}")
    k2.metric("⏱️ Avg Lead Time",      f"{avg_lead_time:.1f} days")
    k3.metric("⚠️ Delay Rate",         f"{delay_pct:.1f}%")
    k4.metric("🛣️ Unique Routes",      f"{total_routes:,}")
    k5.metric("💰 Total Sales",        f"${total_sales:,.0f}")
    k6.metric("🏆 Avg Efficiency",     f"{avg_efficiency:.1f}/100")

    st.divider()

    # Route aggregation
    route_agg = (
        fdf.groupby("Route")
        .agg(
            Total_Shipments=("Order ID", "count"),
            Avg_Lead_Time=("Lead Time (Days)", "mean"),
            Std_Lead_Time=("Lead Time (Days)", "std"),
            Delay_Rate=("Is Delayed", "mean"),
            Avg_Efficiency=("Efficiency Score", "mean"),
            Total_Sales=("Sales", "sum"),
        )
        .reset_index()
    )
    route_agg["Delay_Rate_%"] = route_agg["Delay_Rate"] * 100
    route_agg = route_agg.sort_values("Avg_Lead_Time")

    top10    = route_agg.head(10)
    bottom10 = route_agg.nlargest(10, "Avg_Lead_Time")

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown('<div class="section-title">🏆 Top 10 Most Efficient Routes</div>', unsafe_allow_html=True)
        fig_top = px.bar(
            top10, x="Avg_Lead_Time", y="Route", orientation="h",
            color="Avg_Lead_Time",
            color_continuous_scale="Greens_r",
            text=top10["Avg_Lead_Time"].round(1),
            labels={"Avg_Lead_Time": "Avg Lead Time (days)", "Route": ""},
        )
        fig_top.update_traces(textposition="outside")
        fig_top.update_layout(
            height=420, showlegend=False, coloraxis_showscale=False,
            yaxis=dict(autorange="reversed"),
            margin=dict(l=10, r=30, t=20, b=20),
        )
        st.plotly_chart(fig_top, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title">🔴 Bottom 10 Least Efficient Routes</div>', unsafe_allow_html=True)
        fig_bot = px.bar(
            bottom10, x="Avg_Lead_Time", y="Route", orientation="h",
            color="Avg_Lead_Time",
            color_continuous_scale="Reds",
            text=bottom10["Avg_Lead_Time"].round(1),
            labels={"Avg_Lead_Time": "Avg Lead Time (days)", "Route": ""},
        )
        fig_bot.update_traces(textposition="outside")
        fig_bot.update_layout(
            height=420, showlegend=False, coloraxis_showscale=False,
            yaxis=dict(autorange="reversed"),
            margin=dict(l=10, r=30, t=20, b=20),
        )
        st.plotly_chart(fig_bot, use_container_width=True)

    st.divider()
    st.markdown('<div class="section-title">Route Performance Leaderboard</div>', unsafe_allow_html=True)

    display_cols = {
        "Route": "Route",
        "Total_Shipments": "Shipments",
        "Avg_Lead_Time": "Avg Lead Time (days)",
        "Std_Lead_Time": "Std Dev (days)",
        "Delay_Rate_%": "Delay Rate (%)",
        "Avg_Efficiency": "Efficiency Score",
        "Total_Sales": "Total Sales ($)",
    }
    leaderboard = route_agg.rename(columns=display_cols)[list(display_cols.values())]
    leaderboard = leaderboard.round(2)
    leaderboard["Delay Rate (%)"] = leaderboard["Delay Rate (%)"].map("{:.1f}%".format)
    leaderboard["Total Sales ($)"] = leaderboard["Total Sales ($)"].map("${:,.0f}".format)

    st.dataframe(leaderboard, use_container_width=True, height=380)

    # Lead time distribution
    st.markdown('<div class="section-title">Lead Time Distribution by Factory</div>', unsafe_allow_html=True)
    fig_box = px.box(
        fdf, x="Factory", y="Lead Time (Days)", color="Factory",
        points="outliers",
        labels={"Lead Time (Days)": "Lead Time (days)"},
    )
    fig_box.update_layout(height=380, showlegend=False, margin=dict(t=20))
    st.plotly_chart(fig_box, use_container_width=True)


# ══════════════════════════════════════════════
# TAB 2 — GEOGRAPHIC MAP
# ══════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-title">🗺️ US State-Level Shipping Efficiency Heatmap</div>', unsafe_allow_html=True)

    state_agg = (
        fdf.groupby("State/Province")
        .agg(
            Avg_Lead_Time=("Lead Time (Days)", "mean"),
            Total_Shipments=("Order ID", "count"),
            Delay_Rate=("Is Delayed", "mean"),
            Avg_Efficiency=("Efficiency Score", "mean"),
            Total_Sales=("Sales", "sum"),
        )
        .reset_index()
    )
    state_agg["Delay_Rate_%"] = (state_agg["Delay_Rate"] * 100).round(1)

    # US state abbreviations lookup
    us_state_abbrev = {
        'Alabama': 'AL','Alaska': 'AK','Arizona': 'AZ','Arkansas': 'AR',
        'California': 'CA','Colorado': 'CO','Connecticut': 'CT','Delaware': 'DE',
        'Florida': 'FL','Georgia': 'GA','Hawaii': 'HI','Idaho': 'ID',
        'Illinois': 'IL','Indiana': 'IN','Iowa': 'IA','Kansas': 'KS',
        'Kentucky': 'KY','Louisiana': 'LA','Maine': 'ME','Maryland': 'MD',
        'Massachusetts': 'MA','Michigan': 'MI','Minnesota': 'MN','Mississippi': 'MS',
        'Missouri': 'MO','Montana': 'MT','Nebraska': 'NE','Nevada': 'NV',
        'New Hampshire': 'NH','New Jersey': 'NJ','New Mexico': 'NM','New York': 'NY',
        'North Carolina': 'NC','North Dakota': 'ND','Ohio': 'OH','Oklahoma': 'OK',
        'Oregon': 'OR','Pennsylvania': 'PA','Rhode Island': 'RI','South Carolina': 'SC',
        'South Dakota': 'SD','Tennessee': 'TN','Texas': 'TX','Utah': 'UT',
        'Vermont': 'VT','Virginia': 'VA','Washington': 'WA','West Virginia': 'WV',
        'Wisconsin': 'WI','Wyoming': 'WY','District of Columbia': 'DC',
    }
    state_agg["State Code"] = state_agg["State/Province"].map(us_state_abbrev)

    metric_choice = st.selectbox(
        "Color metric",
        ["Avg_Lead_Time", "Delay_Rate_%", "Avg_Efficiency", "Total_Shipments"],
        format_func=lambda x: {
            "Avg_Lead_Time": "Average Lead Time (days)",
            "Delay_Rate_%": "Delay Rate (%)",
            "Avg_Efficiency": "Efficiency Score",
            "Total_Shipments": "Total Shipments",
        }[x],
    )

    color_scales = {
        "Avg_Lead_Time": "Reds",
        "Delay_Rate_%": "OrRd",
        "Avg_Efficiency": "Greens",
        "Total_Shipments": "Blues",
    }

    fig_map = px.choropleth(
        state_agg.dropna(subset=["State Code"]),
        locations="State Code",
        locationmode="USA-states",
        color=metric_choice,
        scope="usa",
        hover_name="State/Province",
        hover_data={
            "State Code": False,
            "Avg_Lead_Time": ":.1f",
            "Delay_Rate_%": ":.1f",
            "Avg_Efficiency": ":.1f",
            "Total_Shipments": ":,",
        },
        color_continuous_scale=color_scales[metric_choice],
        labels={
            "Avg_Lead_Time": "Avg Lead Time (days)",
            "Delay_Rate_%": "Delay Rate (%)",
            "Avg_Efficiency": "Efficiency Score",
            "Total_Shipments": "Shipments",
        },
    )

    # Add factory markers
    factory_df = pd.DataFrame([
        {"Factory": k, "lat": v["lat"], "lon": v["lon"]} for k, v in FACTORY_COORDS.items()
    ])
    fig_map.add_trace(go.Scattergeo(
        lat=factory_df["lat"],
        lon=factory_df["lon"],
        text=factory_df["Factory"],
        mode="markers+text",
        textposition="top center",
        marker=dict(size=14, color="#ff6b35", symbol="star", line=dict(color="white", width=1)),
        name="Factories",
        showlegend=True,
        textfont=dict(size=9, color="#1a1a2e"),
    ))

    fig_map.update_layout(
        height=560,
        geo=dict(showlakes=True, lakecolor="lightblue"),
        margin=dict(l=0, r=0, t=20, b=0),
        legend=dict(x=0.85, y=0.1),
    )
    st.plotly_chart(fig_map, use_container_width=True)

    # Bottleneck table
    st.markdown('<div class="section-title">🚨 Geographic Bottleneck Analysis</div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**High Avg Lead Time States**")
        worst_lt = state_agg.nlargest(10, "Avg_Lead_Time")[
            ["State/Province", "Avg_Lead_Time", "Total_Shipments", "Delay_Rate_%"]
        ].rename(columns={"Avg_Lead_Time": "Avg Lead Time", "Total_Shipments": "Shipments", "Delay_Rate_%": "Delay %"})
        worst_lt["Avg Lead Time"] = worst_lt["Avg Lead Time"].round(1)
        st.dataframe(worst_lt, use_container_width=True, hide_index=True)

    with col2:
        st.markdown("**High Volume + Poor Performance States**")
        # Score: high volume × high delay
        state_agg["Bottleneck Score"] = (
            (state_agg["Total_Shipments"] / state_agg["Total_Shipments"].max()) *
            (state_agg["Delay_Rate_%"] / 100)
        )
        bottleneck = state_agg.nlargest(10, "Bottleneck Score")[
            ["State/Province", "Total_Shipments", "Delay_Rate_%", "Avg_Lead_Time", "Bottleneck Score"]
        ].rename(columns={
            "Total_Shipments": "Shipments",
            "Delay_Rate_%": "Delay %",
            "Avg_Lead_Time": "Avg Lead Time",
            "Bottleneck Score": "Bottleneck Score",
        })
        bottleneck["Bottleneck Score"] = bottleneck["Bottleneck Score"].round(3)
        st.dataframe(bottleneck, use_container_width=True, hide_index=True)

    # Regional summary
    st.markdown('<div class="section-title">Regional Performance Summary</div>', unsafe_allow_html=True)
    region_agg = (
        fdf.groupby("Region")
        .agg(
            Shipments=("Order ID", "count"),
            Avg_Lead_Time=("Lead Time (Days)", "mean"),
            Delay_Rate=("Is Delayed", "mean"),
            Efficiency=("Efficiency Score", "mean"),
        )
        .reset_index()
    )
    region_agg["Delay %"] = (region_agg["Delay_Rate"] * 100).round(1)

    fig_region = px.bar(
        region_agg.sort_values("Avg_Lead_Time"),
        x="Region", y="Avg_Lead_Time",
        color="Delay %",
        color_continuous_scale="RdYlGn_r",
        text=region_agg["Avg_Lead_Time"].round(1),
        labels={"Avg_Lead_Time": "Avg Lead Time (days)"},
    )
    fig_region.update_traces(textposition="outside")
    fig_region.update_layout(height=360, margin=dict(t=20))
    st.plotly_chart(fig_region, use_container_width=True)


# ══════════════════════════════════════════════
# TAB 3 — SHIP MODE ANALYSIS
# ══════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-title">🚚 Ship Mode Performance Comparison</div>', unsafe_allow_html=True)

    mode_agg = (
        fdf.groupby("Ship Mode")
        .agg(
            Shipments=("Order ID", "count"),
            Avg_Lead_Time=("Lead Time (Days)", "mean"),
            Median_Lead_Time=("Lead Time (Days)", "median"),
            Std_Lead_Time=("Lead Time (Days)", "std"),
            Delay_Rate=("Is Delayed", "mean"),
            Avg_Efficiency=("Efficiency Score", "mean"),
            Total_Sales=("Sales", "sum"),
            Avg_Gross_Profit=("Gross Profit", "mean"),
        )
        .reset_index()
    )
    mode_agg["Delay %"] = (mode_agg["Delay_Rate"] * 100).round(1)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Avg Lead Time by Ship Mode**")
        fig_mode_lt = px.bar(
            mode_agg.sort_values("Avg_Lead_Time"),
            x="Ship Mode", y="Avg_Lead_Time",
            color="Ship Mode",
            text=mode_agg["Avg_Lead_Time"].round(1),
            labels={"Avg_Lead_Time": "Avg Lead Time (days)"},
        )
        fig_mode_lt.update_traces(textposition="outside")
        fig_mode_lt.update_layout(height=360, showlegend=False, margin=dict(t=10))
        st.plotly_chart(fig_mode_lt, use_container_width=True)

    with col2:
        st.markdown("**Delay Rate by Ship Mode**")
        fig_mode_delay = px.bar(
            mode_agg.sort_values("Delay %"),
            x="Ship Mode", y="Delay %",
            color="Delay %",
            color_continuous_scale="RdYlGn_r",
            text=mode_agg["Delay %"].map("{:.1f}%".format),
            labels={"Delay %": "Delay Rate (%)"},
        )
        fig_mode_delay.update_traces(textposition="outside")
        fig_mode_delay.update_layout(height=360, coloraxis_showscale=False, margin=dict(t=10))
        st.plotly_chart(fig_mode_delay, use_container_width=True)

    # Violin
    st.markdown('<div class="section-title">Lead Time Distribution by Ship Mode</div>', unsafe_allow_html=True)
    fig_violin = px.violin(
        fdf, x="Ship Mode", y="Lead Time (Days)", color="Ship Mode",
        box=True, points="outliers",
        labels={"Lead Time (Days)": "Lead Time (days)"},
    )
    fig_violin.update_layout(height=400, showlegend=False, margin=dict(t=10))
    st.plotly_chart(fig_violin, use_container_width=True)

    # Cost-time tradeoff
    st.markdown('<div class="section-title">Cost-Time Trade-off Analysis</div>', unsafe_allow_html=True)
    fig_scatter = px.scatter(
        fdf.sample(min(3000, len(fdf)), random_state=42),
        x="Lead Time (Days)", y="Gross Profit",
        color="Ship Mode", size="Sales",
        opacity=0.6,
        labels={"Lead Time (Days)": "Lead Time (days)", "Gross Profit": "Gross Profit ($)"},
        hover_data=["Factory", "State/Province", "Product Name"],
    )
    fig_scatter.update_layout(height=440, margin=dict(t=10))
    st.plotly_chart(fig_scatter, use_container_width=True)

    st.markdown('<div class="section-title">Ship Mode Summary Table</div>', unsafe_allow_html=True)
    mode_display = mode_agg.copy()
    mode_display["Total Sales"] = mode_display["Total_Sales"].map("${:,.0f}".format)
    mode_display["Avg Gross Profit"] = mode_display["Avg_Gross_Profit"].map("${:.2f}".format)
    mode_display = mode_display.rename(columns={
        "Avg_Lead_Time": "Avg Lead Time", "Median_Lead_Time": "Median Lead Time",
        "Std_Lead_Time": "Std Dev", "Avg_Efficiency": "Efficiency Score",
    })
    show_cols = ["Ship Mode", "Shipments", "Avg Lead Time", "Median Lead Time",
                 "Std Dev", "Delay %", "Efficiency Score", "Total Sales", "Avg Gross Profit"]
    mode_display = mode_display[show_cols].round(2)
    st.dataframe(mode_display, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════
# TAB 4 — ROUTE DRILL-DOWN
# ══════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-title">🔍 State-Level Performance Insights</div>', unsafe_allow_html=True)

    sel_state = st.selectbox("Select a State / Province", sorted(fdf["State/Province"].unique()))
    state_df  = fdf[fdf["State/Province"] == sel_state]

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Shipments", f"{len(state_df):,}")
    s2.metric("Avg Lead Time", f"{state_df['Lead Time (Days)'].mean():.1f} days")
    s3.metric("Delay Rate", f"{state_df['Is Delayed'].mean()*100:.1f}%")
    s4.metric("Total Sales", f"${state_df['Sales'].sum():,.0f}")

    col_a, col_b = st.columns(2)

    with col_a:
        # Lead time by factory for selected state
        factory_state = state_df.groupby("Factory")["Lead Time (Days)"].mean().reset_index()
        fig_fs = px.bar(
            factory_state, x="Factory", y="Lead Time (Days)", color="Factory",
            text=factory_state["Lead Time (Days)"].round(1),
            title=f"Avg Lead Time by Factory → {sel_state}",
        )
        fig_fs.update_traces(textposition="outside")
        fig_fs.update_layout(showlegend=False, height=320, margin=dict(t=40))
        st.plotly_chart(fig_fs, use_container_width=True)

    with col_b:
        # Ship mode breakdown
        mode_state = state_df.groupby("Ship Mode")["Lead Time (Days)"].mean().reset_index()
        fig_ms = px.pie(
            mode_state, names="Ship Mode", values="Lead Time (Days)",
            title=f"Avg Lead Time Share by Ship Mode → {sel_state}",
        )
        fig_ms.update_layout(height=320, margin=dict(t=40))
        st.plotly_chart(fig_ms, use_container_width=True)

    # Order-level shipment timeline
    st.markdown('<div class="section-title">Order-Level Shipment Timeline</div>', unsafe_allow_html=True)
    timeline_df = state_df[["Order ID", "Order Date", "Ship Date", "Lead Time (Days)",
                             "Factory", "Ship Mode", "Product Name", "Sales", "Is Delayed"]].copy()
    timeline_df = timeline_df.sort_values("Order Date", ascending=False).head(200)

    fig_tl = px.scatter(
        timeline_df,
        x="Order Date", y="Lead Time (Days)",
        color="Is Delayed",
        symbol="Ship Mode",
        hover_data=["Order ID", "Factory", "Product Name", "Sales"],
        color_discrete_map={True: "#e74c3c", False: "#2ecc71"},
        labels={"Lead Time (Days)": "Lead Time (days)", "Is Delayed": "Delayed?"},
        title=f"Shipment Timeline — {sel_state} (last 200 orders)",
    )
    fig_tl.add_hline(y=lt_threshold, line_dash="dash", line_color="orange",
                     annotation_text=f"Delay Threshold ({lt_threshold} days)")
    fig_tl.update_layout(height=400, margin=dict(t=40))
    st.plotly_chart(fig_tl, use_container_width=True)

    # Product drill-down
    st.markdown('<div class="section-title">Product Performance in Selected State</div>', unsafe_allow_html=True)
    prod_state = (
        state_df.groupby("Product Name")
        .agg(
            Shipments=("Order ID", "count"),
            Avg_Lead_Time=("Lead Time (Days)", "mean"),
            Delay_Rate=("Is Delayed", "mean"),
            Total_Sales=("Sales", "sum"),
        )
        .reset_index()
        .sort_values("Avg_Lead_Time")
    )
    prod_state["Delay %"] = (prod_state["Delay_Rate"] * 100).round(1)
    fig_prod = px.bar(
        prod_state, x="Avg_Lead_Time", y="Product Name", orientation="h",
        color="Delay %", color_continuous_scale="RdYlGn_r",
        text=prod_state["Avg_Lead_Time"].round(1),
        labels={"Avg_Lead_Time": "Avg Lead Time (days)", "Product Name": ""},
    )
    fig_prod.update_traces(textposition="outside")
    fig_prod.update_layout(height=400, margin=dict(t=10))
    st.plotly_chart(fig_prod, use_container_width=True)


# ══════════════════════════════════════════════
# TAB 5 — RAW DATA
# ══════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-title">📋 Filtered Dataset</div>', unsafe_allow_html=True)
    st.write(f"Showing **{len(fdf):,}** rows | {fdf['Order ID'].nunique():,} unique orders")

    show_cols_raw = [
        "Row ID", "Order ID", "Order Date", "Ship Date", "Lead Time (Days)",
        "Ship Mode", "Factory", "Route", "Customer ID", "City", "State/Province",
        "Region", "Division", "Product Name", "Sales", "Units", "Gross Profit",
        "Cost", "Efficiency Score", "Is Delayed"
    ]
    st.dataframe(fdf[show_cols_raw], use_container_width=True, height=500)

    csv_data = fdf[show_cols_raw].to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered Data (CSV)",
        data=csv_data,
        file_name="nassau_candy_filtered.csv",
        mime="text/csv",
    )

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.divider()
st.markdown(
    "<center><small>Nassau Candy Distributor · Shipping Route Efficiency Analysis · "
    "Built with Streamlit &amp; Plotly · Data-Driven Logistics Intelligence</small></center>",
    unsafe_allow_html=True,
)

