import json
import pandas as pd
import google.generativeai as genai


class LLMInsightEngine:

    def __init__(self, api_key: str, model_name: str = "gemini-2.5-flash"):
        """
        Initialize Gemini LLM Insight Engine.
        :param api_key: Google API key.
        :param model_name: Name of the Gemini model to use (default: "gemini-2.5-flash").
        """
        genai.configure(api_key=api_key)
        self.model_name = model_name
        self.model = genai.GenerativeModel(model_name)

    # -----------------------------
    # Load CSV and JSON helpers
    # -----------------------------
    def _load_dataframe(self, path):
        try:
            return pd.read_csv(path)
        except Exception as e:
            raise RuntimeError(f"Failed to load CSV: {path}. Error: {e}")

    def _load_json(self, path):
        try:
            with open(path, "r") as f:
                return json.load(f)
        except Exception as e:
            raise RuntimeError(f"Failed to load JSON: {path}. Error: {e}")

    # -----------------------------
    # Main Insight Function
    # -----------------------------
    def generate_insights(
        self,
        forecast_csv: str,
        schedule_csv: str,
        summary_json: str
    ) -> str:

        # Load all inputs
        forecast_df = self._load_dataframe(forecast_csv)
        schedule_df = self._load_dataframe(schedule_csv)
        summary_dict = self._load_json(summary_json)

        # Convert data to readable text
        forecast_text = forecast_df.to_string(index=False)
        schedule_text = schedule_df.to_string(index=False)
        summary_text = json.dumps(summary_dict, indent=2)

        # The prompt
        prompt = f"""
You are an AI Workforce Planning Analyst for a supermarket chain.

Your job is to generate a **professional executive summary** with:
- 7-day demand patterns (weather, weekends, holidays)
- Staffing requirements vs assignments
- Overtime usage and risk areas
- Understaffing issues
- Cost drivers
- Practical recommendations to optimize workforce

Below is the complete dataset:

--------------------------------------------------------
📊 DEMAND FORECAST (7 days):
{forecast_text}

--------------------------------------------------------
👥 DAILY SCHEDULE (role assignments + cost):
{schedule_text}

--------------------------------------------------------
📘 SUMMARY KPIs:
{summary_text}

--------------------------------------------------------
Create a polished summary under sections:

### 📈 Demand Overview
### 🧑‍🤝‍🧑 Staffing Analysis
### ⏱ Overtime & Workload Risks
### 💰 Cost Breakdown
### ⚠️ Understaffing Alerts
### ✅ Recommendations (3–6)

Keep it actionable, concise, and business-friendly.
"""

        # Call Google Gemini
        response = self.model.generate_content(
            prompt,
            generation_config={
                "max_output_tokens": 5008,
                "temperature": 0.5
            }
        )

        return response.text
