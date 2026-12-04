import altair as alt
import pandas as pd
import streamlit as st

import ui
from prediction import explain_factors

latest = st.session_state.get("latest")

st.html('<div class="dp-eyebrow">Step 2 of 2</div>')
st.title("Your Results")

if latest is None:
    st.info("You haven't completed an assessment yet. It takes about two minutes.", icon=":material/info:")
    if st.button("Start Risk Assessment", type="primary", icon=":material/arrow_forward:"):
        st.switch_page("app_pages/assessment.py")
    ui.footer()
    st.stop()

p, threshold, level = latest["probability"], latest["threshold"], latest["level"]
style = ui.LEVELS[level]
st.caption(f"Assessment completed {latest['time']} · Age {latest['age']} · {latest['gender']}")

left, right = st.columns([1, 1.25], gap="large")
with left:
    t_pct, h_pct, m_pct = threshold * 100, 80, min(max(p * 100, 1), 99)
    st.html(f"""
    <div class="dp-status" style="background:{style['bg']};border-color:{style['border']}" role="status">
      <div class="dp-status-head" style="color:{style['fg']}">
        <span class="dp-status-icon" style="background:{style['fg']}" aria-hidden="true">{style['icon']}</span>
        {style['title']}
      </div>
      <div class="dp-prob">{p:.0%}</div>
      <div class="dp-muted">estimated probability of diabetes</div>
      <div class="dp-meter" aria-hidden="true" style="background:linear-gradient(90deg,#DCFCE7 0%,#DCFCE7 {t_pct}%,
           #FEF3C7 {t_pct}%,#FEF3C7 {h_pct}%,#FEE2E2 {h_pct}%,#FEE2E2 100%)">
        <div class="dp-meter-marker" style="left:calc({m_pct}% - 2px)"></div>
      </div>
      <div class="dp-meter-scale"><span>Low</span><span>Elevated · {threshold:.0%}+</span><span>High · 80%+</span></div>
      <p style="margin:1rem 0 0 0;color:#334155">{style['text']}</p>
    </div>""")

with right:
    with st.container(border=True):
        st.subheader("What this means")
        n = sum(latest["symptoms"].values())
        if level == "Low":
            st.markdown(f"You reported **{n} of 14** symptoms. Based on these answers, the model does not see a "
                        "strong diabetes pattern. Symptoms can be mild early on, so regular check-ups are still a good idea, "
                        "especially if diabetes runs in your family.")
        else:
            st.markdown(f"You reported **{n} of 14** symptoms. The model flags your answers because they resemble "
                        "people who were diagnosed with diabetes. **This is not a diagnosis.** Many of these symptoms "
                        "have other causes.")
        st.markdown("**Recommended next step**")
        if level == "High":
            st.markdown("Book an appointment with a doctor **soon** and ask for a blood sugar test (HbA1c or fasting glucose).")
        elif level == "Elevated":
            st.markdown("Talk to a doctor or pharmacist about a blood sugar test (HbA1c or fasting glucose).")
        else:
            st.markdown("No urgent action is suggested. See a doctor if new symptoms appear or your current ones get worse.")

st.write("")
with st.container(border=True):
    st.subheader("What influenced your result")
    factors = explain_factors(latest["age"], latest["gender"] == "Male", latest["symptoms"])
    if not factors:
        st.markdown("You didn't report any symptoms, so your estimate is driven mainly by your age and gender. "
                    "People in the data with no symptoms were very rarely diagnosed with diabetes.")
    else:
        st.markdown("How many percentage points each symptom you reported adds to (+) or takes away from (−) your "
                    "estimate. To get each value, the model was re-run with that one answer changed to *No*.")
        df = pd.DataFrame(factors)
        df["points"] = (df["effect"] * 100).round(1)
        df["text"] = df["points"].map(lambda v: f"{v:+.1f} pts")
        base = alt.Chart(df).encode(
            y=alt.Y("label:N", sort=df["label"].tolist(), title=None, axis=alt.Axis(labelLimit=220, labelFontSize=13,
                                                                     labelColor=ui.NAVY, ticks=False, domain=False)),
            x=alt.X("points:Q", title="Effect on your estimate (percentage points)",
                    axis=alt.Axis(grid=True, gridColor=ui.GRID, domain=False, tickCount=5, labelColor=ui.MUTED,
                                  titleColor=ui.MUTED, titleFontWeight="normal")),
            tooltip=[alt.Tooltip("label:N", title="Symptom"), alt.Tooltip("text:N", title="Effect")],
        )
        bars = base.mark_bar(color=ui.BLUE_SERIES, cornerRadiusEnd=4, height={"band": 0.62})
        labels = (base.mark_text(align="left", dx=6, color=ui.NAVY, fontSize=12)
                  .transform_calculate(pos="max(datum.points, 0)")
                  .encode(x="pos:Q", text="text:N"))
        chart = (bars + labels).properties(height=alt.Step(42)).configure_view(stroke=None)
        st.altair_chart(chart, width="stretch")
        st.caption("Symptoms you answered No to aren't shown. A small effect means the model's estimate barely "
                   "changes with that answer, given everything else you reported.")

st.write("")
c1, c2, _ = st.columns([1, 1, 2])
if c1.button("View insights", type="primary", icon=":material/insights:", width="stretch"):
    st.switch_page("app_pages/insights.py")
if c2.button("Retake assessment", icon=":material/refresh:", width="stretch"):
    st.switch_page("app_pages/assessment.py")

st.write("")
ui.disclaimer()
ui.footer()
