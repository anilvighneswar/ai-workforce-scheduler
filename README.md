# 🛒 AI Workforce Scheduler
### AI-Driven Demand Forecasting & Smart Staff Scheduling for Retail Supermarkets

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red?logo=streamlit)
![Gemini](https://img.shields.io/badge/LLM-Google%20Gemini-orange?logo=google)
![Prophet](https://img.shields.io/badge/Model-Facebook%20Prophet-green)
![Retail](https://img.shields.io/badge/UseCase-Retail%20Workforce%20Planning-yellow)
![License](https://img.shields.io/badge/Version-1.0-brightgreen)

---

## 🎯 Problem Statement

Working for a **retail supermarket chain client**, I identified that staff scheduling is manually done and highly affected by weather, holidays, and unpredictable footfall. This leads to overstaffing, understaffing, overtime spikes, and inconsistent planning.

This project solves that by building a fully automated **AI Workforce Scheduler**.

---

## 🚀 Solution Overview

A hybrid **ML + LLM** application that:
- Forecasts demand (Prophet)
- Uses weather + holiday APIs
- Calculates staffing needs
- Generates weekly schedule
- Produces LLM-based insights
- Provides a Streamlit UI

---

## 🧱 Architecture

```
Historical Data
   |
   |-- Weather API (Open-Meteo)
   |-- Holiday API (Calendarific)
   v
Enriched Dataset
   v
Prophet Forecast
   v
Staffing Engine
   v
Schedule + Summary
   v
Gemini LLM Insights
   v
Streamlit UI
```
## 🧩 Design Rationale

I chose a **hybrid ML + LLM architecture** because each part solves a different real-world problem for retail workforce planning:

- **Prophet handles the numbers well** — it’s reliable for footfall forecasting, works great with limited historical data, and gives stable day-level predictions that retail stores actually need.

- **LLMs handle the business reasoning** — managers don’t want raw CSVs; they want clean summaries, risks, insights, and explanations. LLMs are perfect for turning data into insights.

- **APIs like Weather + Calendarific enrich the data** — these signals directly impact store traffic, so adding them creates a more realistic forecast and adding more api can enrich the forecast in future scope.

- **Streamlit was chosen for fast iteration** — I wanted to quickly build a dashboard that looks professional without complex frontend code.
---

## 🧠 Key Features

### 📈 AI Footfall Forecasting
- Prophet-based forecast
- Weather + holiday enrichment
- Weekly calendar
- Trend charts

### 🧑‍🤝‍🧑 Workforce Scheduling
- Automatic staffing
- Overtime handling
- Cost summary
- Assignment table

### 🤖 Executive Insights (LLM)
- Gemini-generated summary
- Bottleneck detection
- Cost/OT insights

### 💬 Ask-Your-Data Chat
- Natural language Q&A
- LLM answers based on structured data

### 🎨 Modern UI

---

## ⚙️ Installation

### 1️⃣ Install dependencies
```bash
pip install -r requirements.txt
```

### 2️⃣ Create `.env`
```
GOOGLE_API_KEY=your_google_api_key
```

### 3️⃣ Run
```bash
streamlit run app/main.py
```

---

## 📊 Outputs

| File | Description |
|------|-------------|
| store_demand_forecast_next7days.csv | Forecast |
| schedule_by_day.csv | Staffing |
| assignments_detailed.csv | Employee assignment |
| schedule_summary.json | KPIs |

---

## 🔮 Future Enhancements
- Multi-shift scheduling
- Multi-store support
- Employee CRUD
- Dynamic forecast range
- POS/HR integrations
- RAG-based analytics chat

---

## 👨‍💻 Developer
**Vighneswar Anil**  
Version **1.0**
