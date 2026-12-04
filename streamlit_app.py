"""DiaPredict: diabetes risk screening app.  Run:  streamlit run streamlit_app.py  ->  http://localhost:8501"""
from pathlib import Path

import streamlit as st

import ui

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="DiaPredict: Diabetes Risk Assessment", page_icon="🩺", layout="wide")
ui.apply_style()
st.logo(str(ROOT / "assets" / "logo.svg"), size="large")

PAGES = {
    "home": st.Page("app_pages/home.py", title="Home", icon=":material/home:", default=True),
    "assessment": st.Page("app_pages/assessment.py", title="Risk Assessment", icon=":material/assignment:"),
    "results": st.Page("app_pages/results.py", title="Results", icon=":material/monitor_heart:"),
    "insights": st.Page("app_pages/insights.py", title="Insights", icon=":material/insights:"),
    "about": st.Page("app_pages/about.py", title="How It Works", icon=":material/info:"),
}
st.session_state["pages"] = PAGES

st.navigation(list(PAGES.values()), position="top").run()
