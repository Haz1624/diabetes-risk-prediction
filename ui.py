"""Shared look & feel for DiaPredict: CSS, small HTML components, session history."""
from datetime import datetime
from html import escape

import streamlit as st

NAVY = "#0F2A4A"
TEAL = "#0F766E"
BLUE_SERIES = "#2F6FD6"   # chart series 1 (validated pair)
TEAL_SERIES = "#0E9F8A"   # chart series 2
MUTED = "#5B6B7F"
GRID = "#E2E8F0"

# Status colours: always shown with an icon and a text label, never colour alone
LEVELS = {
    "Low": {"fg": "#166534", "bg": "#ECFDF3", "border": "#BBF7D0", "icon": "✓",
            "title": "Low risk",
            "text": "Your answers look similar to people in the data who did not have diabetes."},
    "Elevated": {"fg": "#92400E", "bg": "#FFFBEB", "border": "#FDE68A", "icon": "!",
                 "title": "Elevated risk",
                 "text": "Some of your answers match patterns seen in people with diabetes."},
    "High": {"fg": "#991B1B", "bg": "#FEF2F2", "border": "#FECACA", "icon": "!",
             "title": "High risk",
             "text": "Your answers closely match patterns seen in people with diabetes."},
}

CSS = f"""
<style>
[data-testid="stMainBlockContainer"], .block-container {{
  padding-top: 5.5rem !important; padding-bottom: 3rem; max-width: 1080px; }}
h1, h2, h3 {{ color: {NAVY}; letter-spacing: -0.015em; }}
h1 {{ font-weight: 700; }}
h3 {{ font-size: 1.3rem !important; font-weight: 600 !important; }}
p, li {{ line-height: 1.6; }}

/* Bordered containers become cards */
[data-testid="stVerticalBlockBorderWrapper"] {{
  background: #FFFFFF; box-shadow: 0 1px 2px rgba(15, 42, 74, 0.05), 0 2px 8px rgba(15, 42, 74, 0.04);
}}

.dp-eyebrow {{ color: {TEAL}; font-weight: 600; font-size: 0.8rem; letter-spacing: 0.08em;
  text-transform: uppercase; margin-bottom: 0.4rem; }}
.dp-hero h1 {{ font-size: clamp(2rem, 4.2vw, 2.9rem); line-height: 1.12; margin: 0 0 0.8rem 0; padding: 0; }}
.dp-lead {{ font-size: 1.08rem; color: {MUTED}; max-width: 36rem; margin-bottom: 0.4rem; }}
.dp-muted {{ color: {MUTED}; font-size: 0.92rem; }}

.dp-card {{ background: #FFFFFF; border: 1px solid {GRID}; border-radius: 12px; padding: 1.25rem 1.3rem;
  height: 100%; box-shadow: 0 1px 2px rgba(15, 42, 74, 0.05); }}
.dp-card h4 {{ margin: 0.55rem 0 0.35rem 0; font-size: 1.02rem; color: {NAVY}; font-weight: 600; padding: 0; }}
.dp-card p {{ margin: 0; color: {MUTED}; font-size: 0.93rem; }}
.dp-step {{ display: inline-flex; align-items: center; justify-content: center; width: 30px; height: 30px;
  border-radius: 8px; background: #E6F4F1; color: {TEAL}; font-weight: 700; font-size: 0.9rem; }}

.dp-stat {{ font-size: 1.9rem; font-weight: 700; color: {NAVY}; line-height: 1.1; }}
.dp-stat-label {{ color: {MUTED}; font-size: 0.85rem; margin-top: 0.2rem; }}

.dp-panel {{ background: #FFFFFF; border: 1px solid {GRID}; border-radius: 12px; padding: 1.4rem 1.5rem; }}
.dp-hero-panel {{ background: linear-gradient(180deg, #FFFFFF 0%, #F3F8F7 100%); }}

.dp-status {{ border-radius: 12px; padding: 1.3rem 1.4rem; border: 1px solid; }}
.dp-status-head {{ display: flex; align-items: center; gap: 0.6rem; font-weight: 700; font-size: 1.15rem; }}
.dp-status-icon {{ display: inline-flex; align-items: center; justify-content: center; width: 26px; height: 26px;
  border-radius: 50%; color: #FFFFFF; font-size: 0.95rem; font-weight: 700; }}
.dp-prob {{ font-size: 3rem; font-weight: 700; color: {NAVY}; line-height: 1; margin: 0.9rem 0 0.2rem 0; }}

.dp-meter {{ position: relative; height: 10px; border-radius: 99px; margin: 1.1rem 0 0.4rem 0;
  background: linear-gradient(90deg, #DCFCE7 0%, #DCFCE7 46%, #FEF3C7 46%, #FEF3C7 80%, #FEE2E2 80%, #FEE2E2 100%); }}
.dp-meter-marker {{ position: absolute; top: -5px; width: 4px; height: 20px; background: {NAVY}; border-radius: 2px;
  box-shadow: 0 0 0 2px #FFFFFF; }}
.dp-meter-scale {{ display: flex; justify-content: space-between; color: {MUTED}; font-size: 0.78rem; }}

.dp-notice {{ display: flex; gap: 0.75rem; align-items: flex-start; background: #F1F5F9; border: 1px solid {GRID};
  border-radius: 10px; padding: 0.85rem 1rem; color: #334155; font-size: 0.9rem; }}
.dp-notice b {{ color: {NAVY}; }}

.dp-footer {{ margin-top: 3rem; padding-top: 1.2rem; border-top: 1px solid {GRID}; color: {MUTED}; font-size: 0.82rem; }}
</style>
"""


def apply_style():
    st.html(CSS)


def card(step: str, title: str, body: str) -> str:
    return (f'<div class="dp-card"><span class="dp-step">{escape(step)}</span>'
            f"<h4>{escape(title)}</h4><p>{escape(body)}</p></div>")


def stat(value: str, label: str) -> str:
    return f'<div class="dp-card"><div class="dp-stat">{escape(value)}</div><div class="dp-stat-label">{escape(label)}</div></div>'


def notice(title: str, body: str, icon: str = "🔒"):
    st.html(f'<div class="dp-notice"><span aria-hidden="true">{icon}</span><div><b>{escape(title)}</b> {escape(body)}</div></div>')


def disclaimer():
    notice("Not a diagnosis.",
           "DiaPredict gives an estimate from self-reported symptoms. Only a blood test (HbA1c or fasting "
           "glucose) ordered by a healthcare professional can confirm diabetes.", icon="ℹ️")


def privacy_notice():
    notice("Your privacy.",
           "Answers are used only to calculate your estimate. They are kept in this browser tab while you use the "
           "app and are never saved to a server or shared. Closing or refreshing the page clears them.")


def footer():
    st.html('<div class="dp-footer">DiaPredict is an educational project. It does not provide medical advice. '
            "Model trained on the UCI Early Stage Diabetes Risk Prediction dataset.</div>")


def history() -> list[dict]:
    return st.session_state.setdefault("history", [])


def add_to_history(entry: dict):
    entry = {**entry, "time": datetime.now().strftime("%d %b %Y, %H:%M")}
    history().append(entry)
    st.session_state["latest"] = entry
