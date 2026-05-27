# 🚛 Backhaul Optimization Dashboard

**Interactive Supply Chain Cost Reduction & Sustainability Tool**
Built by [Vedant Nangare](https://linkedin.com/in/vedantnangare) | MBA + MS Supply Chain Management (STEM) | UT Dallas

---

## 🔍 Problem Statement

Between **20–30% of all US truck miles are driven empty** (ATRI, 2024) — costing the industry **$3.3 billion annually** in deadhead miles. Every empty return trip burns fuel, driver time, and maintenance cost with zero revenue.

This project simulates a US freight network of 500+ shipments and applies a **greedy lane-matching optimization algorithm** to identify and fill empty return trips with available backhaul loads — reducing costs and CO₂ emissions.

---

## 📊 Key Results (500 shipments, 29% empty rate)

| Metric | Value |
|---|---|
| Empty trips identified | ~145 |
| Backhaul matches found | ~60–70 |
| Match rate | ~45% |
| Cost savings | $40,000–$60,000 |
| CO₂ avoided | 8–12 metric tons |

---

## 🗂️ Project Structure

```
backhaul_optimizer/
│
├── data_generator.py     # Synthetic US freight data (500 shipments, 20 cities)
├── optimizer.py          # Greedy backhaul matching algorithm + lane analysis
├── app.py                # Streamlit interactive dashboard
├── requirements.txt      # Dependencies
└── README.md
```

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| Python (pandas, numpy) | Data simulation & processing |
| Plotly | Interactive charts |
| Streamlit | Web app & dashboard |
| Streamlit Cloud | Free public hosting |

---

## 📡 Data Sources

- **ATRI 2024 Operational Cost Benchmarks** — cost per mile, deadhead rate
- **BTS Freight Analysis Framework (FAF5)** — regional freight flow patterns
- **EPA Emission Factors** — 0.000161 metric tons CO₂ per truck mile
- **Simulated dataset** of 500 shipments across 20 major US logistics hubs

---

## 🚀 Run Locally

```bash
git clone https://github.com/yourusername/backhaul-optimizer
cd backhaul-optimizer
pip install -r requirements.txt
streamlit run app.py
```

---

## ☁️ Deploy to Streamlit Cloud (Free)

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Set main file as `app.py`
5. Deploy — get your public URL in 2 minutes

---

## 💡 Business Relevance

- Directly applicable to Tesla, Amazon, NVIDIA logistics networks
- Demonstrates ROI thinking: cost savings + sustainability KPIs
- Scalable to real TMS (Transportation Management System) data
- Framework extensible to ML-based load matching

---

## 📬 Contact

**Vedant Nangare**
MBA + MS Supply Chain Management (STEM) — UT Dallas Jindal School of Management
[LinkedIn](https://linkedin.com/in/vedantnangare) | [GitHub](https://github.com/yourusername)
