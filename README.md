# 🍬 Nassau Candy — Factory-to-Customer Shipping Route Efficiency Analysis

> **Internship Project** | Unified Mentor | Data Analytics

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](YOUR_STREAMLIT_URL_HERE)

---

## 📌 Project Overview

Nassau Candy Distributor ships Wonka-branded candy products from **5 factories** across the US to customers in **48+ states**. This project transforms raw order and shipment data into **route-level operational intelligence** — identifying shipping delays, geographic bottlenecks, and ship mode inefficiencies to enable data-driven logistics decisions.

---

## 🏭 Factory Locations

| Factory | State | Latitude | Longitude |
|---------|-------|----------|-----------|
| Lot's O' Nuts | Arizona | 32.8819 | -111.7680 |
| Wicked Choccy's | Georgia | 32.0762 | -81.0884 |
| Sugar Shack | Minnesota | 48.1191 | -96.1812 |
| Secret Factory | Illinois | 41.4463 | -90.5655 |
| The Other Factory | Tennessee | 35.1175 | -89.9711 |

---

## 📦 Products & Factories

| Division | Product | Factory |
|----------|---------|---------|
| Chocolate | Wonka Bar - Nutty Crunch Surprise | Lot's O' Nuts |
| Chocolate | Wonka Bar - Fudge Mallows | Lot's O' Nuts |
| Chocolate | Wonka Bar - Scrumdiddlyumptious | Lot's O' Nuts |
| Chocolate | Wonka Bar - Milk Chocolate | Wicked Choccy's |
| Chocolate | Wonka Bar - Triple Dazzle Caramel | Wicked Choccy's |
| Sugar | Laffy Taffy, SweeTARTS, Nerds, Fun Dip | Sugar Shack |
| Other | Fizzy Lifting Drinks | Sugar Shack |
| Sugar | Everlasting Gobstopper | Secret Factory |
| Other | Lickable Wallpaper, Wonka Gum | Secret Factory |
| Sugar | Hair Toffee | The Other Factory |
| Other | Kazookles | The Other Factory |

---

## 📊 Dashboard Features

### 5 Interactive Tabs

| Tab | Contents |
|-----|----------|
| 📊 Route Overview | KPIs, top/bottom 10 routes, leaderboard, lead time box plots |
| 🗺️ Geographic Map | US choropleth heatmap, factory markers, bottleneck analysis |
| 🚚 Ship Mode Analysis | Lead time & delay comparisons, violin plots, cost-time scatter |
| 🔍 Route Drill-Down | State-level insights, shipment timeline, product breakdown |
| 📋 Raw Data | Filtered table with CSV download |

### 🎛️ Sidebar Filters
- **Date Range** — Order date picker
- **Region** — Multi-select
- **State / Province** — Multi-select
- **Ship Mode** — Multi-select
- **Factory** — Multi-select
- **Delay Threshold** — Lead-time slider (custom delay classification)

---

## 📈 Key Performance Indicators

| KPI | Description |
|-----|-------------|
| Shipping Lead Time | Ship Date − Order Date (days) |
| Average Lead Time | Mean shipping duration per route |
| Route Volume | Number of orders per route |
| Delay Frequency | % of shipments exceeding threshold |
| Route Efficiency Score | 100 − normalized lead time (0–100 scale) |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.10+ | Core language |
| Streamlit | Web dashboard framework |
| Pandas | Data wrangling & aggregation |
| Plotly Express | Interactive charts & maps |
| NumPy | Numerical computations |

---

## ▶️ Run Locally

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/nassau-candy-shipping-analysis.git
cd nassau-candy-shipping-analysis

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the app
streamlit run app.py
```

The app opens at `http://localhost:8501`

---

## 📁 Repository Structure

```
nassau-candy-shipping-analysis/
├── app.py                          # Streamlit dashboard (706 lines)
├── Nassau Candy Distributor.csv    # Dataset (~10,000 rows, 18 fields)
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

---

## 🔍 Dataset Fields

| Field | Description |
|-------|-------------|
| Row ID | Unique row identifier |
| Order ID | Unique order identifier |
| Order Date | Date the order was placed |
| Ship Date | Date the order was shipped |
| Ship Mode | Shipping method (Standard Class, First Class, etc.) |
| Customer ID | Unique customer identifier |
| City / State / Postal Code | Customer location |
| Division | Product category (Chocolate, Sugar, Other) |
| Region | Geographic sales region |
| Product Name | Full product name |
| Sales | Total sales value ($) |
| Units | Quantity ordered |
| Gross Profit | Sales − Cost |
| Cost | Manufacturing cost |

---

## 🏆 Key Insights

- Routes geographically closest to factories show the **highest efficiency scores**
- **Standard Class** shipping has the highest delay rates but serves the most volume
- Geographic bottlenecks exist in states far from all 5 factory locations
- Delay threshold set at **75th percentile** of lead times for robust classification

---

## 📜 License

This project was created for the **Unified Mentor Internship Program**.  
Dataset provided by [Unified Mentor](https://www.unifiedmentor.com/).

---

<p align="center">Built with ❤️ using Streamlit & Plotly</p>
