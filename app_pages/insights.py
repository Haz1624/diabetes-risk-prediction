import json

import altair as alt
import pandas as pd
import streamlit as st

import ui
from prediction import SHORT_LABELS, symptom_prevalence

st.title("Insights")
st.markdown('<p class="dp-lead">How your answers compare with the 251 patients the model learned from.</p>',
            unsafe_allow_html=True)

latest = st.session_state.get("latest")
hist = ui.history()
if latest is None:
    st.info("Complete an assessment to see insights about your answers.", icon=":material/info:")
    if st.button("Start Risk Assessment", type="primary", icon=":material/arrow_forward:"):
        st.switch_page("app_pages/assessment.py")
    ui.footer()
    st.stop()

symptoms = latest["symptoms"]
reported = [k for k, v in symptoms.items() if v]
classic = [k for k in ("polyuria", "polydipsia") if symptoms[k]]

c1, c2, c3, c4 = st.columns(4, gap="medium")
c1.html(ui.stat(f"{latest['probability']:.0%}", f"Latest estimate · {ui.LEVELS[latest['level']]['title']}"))
c2.html(ui.stat(f"{len(reported)} / 14", "symptoms reported"))
c3.html(ui.stat(f"{len(classic)} / 2", "classic warning signs (urination, thirst)"))
c4.html(ui.stat(str(len(hist)), "assessments this session"))

st.write("")
with st.container(border=True):
    st.subheader("Your symptom profile")
    st.markdown("For each symptom: the share of patients **with** and **without** diabetes who reported it. "
                "Symptoms you reported are shown in **bold**. The further apart the two dots are, the more "
                "that symptom separates the two groups.")
    prev = symptom_prevalence()
    order = prev.sort_values("diabetic", ascending=False)["label"].tolist()
    long = prev.melt(id_vars=["symptom", "label"], value_vars=["diabetic", "not_diabetic"],
                     var_name="group", value_name="share")
    long["group"] = long["group"].map({"diabetic": "People with diabetes", "not_diabetic": "People without diabetes"})
    long["pct"] = (long["share"] * 100).round(0)
    long["you"] = long["symptom"].map(lambda s: "Yes" if symptoms[s] else "No")
    yours = json.dumps([SHORT_LABELS[s] for s in reported])

    y = alt.Y("label:N", sort=order, title=None,
              axis=alt.Axis(labelLimit=220, labelFontSize=13, ticks=False, domain=False, labelColor=ui.NAVY,
                            labelFontWeight=alt.ExprRef(f"indexof({yours}, datum.value) >= 0 ? 700 : 400")))
    x = alt.X("pct:Q", title="Patients who reported the symptom (%)", scale=alt.Scale(domain=[0, 100]),
              axis=alt.Axis(gridColor=ui.GRID, domain=False, tickCount=5, labelColor=ui.MUTED,
                            titleColor=ui.MUTED, titleFontWeight="normal"))
    span = (alt.Chart(prev.assign(lo=prev[["diabetic", "not_diabetic"]].min(axis=1) * 100,
                                  hi=prev[["diabetic", "not_diabetic"]].max(axis=1) * 100))
            .mark_rule(color="#CBD5E1", strokeWidth=2)
            .encode(y=alt.Y("label:N", sort=order), x="lo:Q", x2="hi:Q"))
    dots = (alt.Chart(long).mark_circle(size=130, opacity=1, stroke="#FFFFFF", strokeWidth=2)
            .encode(y=y, x=x,
                    color=alt.Color("group:N", title=None,
                                    scale=alt.Scale(domain=["People with diabetes", "People without diabetes"],
                                                    range=[ui.BLUE_SERIES, ui.TEAL_SERIES]),
                                    legend=alt.Legend(orient="top", labelFontSize=13, labelColor=ui.NAVY,
                                                      symbolSize=130)),
                    tooltip=[alt.Tooltip("label:N", title="Symptom"), alt.Tooltip("group:N", title="Group"),
                             alt.Tooltip("pct:Q", title="Reported it (%)"),
                             alt.Tooltip("you:N", title="Your answer")]))
    st.altair_chart((span + dots).properties(height=520).configure_view(stroke=None), width="stretch")
    with st.expander("View as a table"):
        table = prev.assign(**{"With diabetes (%)": (prev["diabetic"] * 100).round(0).astype(int),
                               "Without diabetes (%)": (prev["not_diabetic"] * 100).round(0).astype(int),
                               "Your answer": prev["symptom"].map(lambda s: "Yes" if symptoms[s] else "No")})
        st.dataframe(table[["label", "With diabetes (%)", "Without diabetes (%)", "Your answer"]]
                     .rename(columns={"label": "Symptom"}).set_index("Symptom").loc[order], width="stretch")

st.write("")
left, right = st.columns([1, 1], gap="large")
with left:
    with st.container(border=True):
        st.subheader("Simple health insights")
        tips = []
        if len(classic) == 2:
            tips.append("You reported **both** frequent urination and excessive thirst. Together, these are the "
                        "strongest signal in the data. A blood sugar test is the easiest way to find out more.")
        elif len(classic) == 1:
            tips.append(f"You reported **{SHORT_LABELS[classic[0]].lower()}**, one of the two strongest signals in "
                        "the data. It can also have other causes, such as drinking more fluids or some medicines.")
        else:
            tips.append("You didn't report frequent urination or excessive thirst, the two strongest early signals "
                        "in the data.")
        if symptoms["obesity"]:
            tips.append("Obesity is a major long-term risk factor for type 2 diabetes. Even a 5–10% weight loss "
                        "can lower that risk.")
        if symptoms["delayed_healing"] or symptoms["visual_blurring"]:
            tips.append("Slow healing and blurred vision can be linked to high blood sugar. Mention them to a doctor "
                        "even if your estimate is low.")
        tips.append("Regular activity (about 150 minutes a week), a balanced diet and routine check-ups help prevent "
                    "type 2 diabetes for everyone.")
        st.markdown("\n".join(f"- {t}" for t in tips))

with right:
    with st.container(border=True):
        st.subheader("Assessment history")
        st.caption("Kept in this browser tab only. Refreshing the page clears it.")
        h = pd.DataFrame(hist)
        h["#"] = range(1, len(h) + 1)
        h["Estimate"] = (h["probability"] * 100).round(0)
        if len(h) >= 2:
            line = (alt.Chart(h).mark_line(color=ui.BLUE_SERIES, strokeWidth=2,
                                           point=alt.OverlayMarkDef(size=80, filled=True, color=ui.BLUE_SERIES))
                    .encode(x=alt.X("#:O", title="Assessment", axis=alt.Axis(labelAngle=0, labelColor=ui.MUTED,
                                                                              titleColor=ui.MUTED, domain=False)),
                            y=alt.Y("Estimate:Q", title="Estimate (%)", scale=alt.Scale(domain=[0, 100]),
                                    axis=alt.Axis(gridColor=ui.GRID, domain=False, labelColor=ui.MUTED,
                                                  titleColor=ui.MUTED, tickCount=5)),
                            tooltip=["#", "time", alt.Tooltip("Estimate:Q", title="Estimate (%)"), "level"]))
            rule = (alt.Chart(pd.DataFrame({"y": [latest["threshold"] * 100]}))
                    .mark_rule(strokeDash=[4, 4], color="#94A3B8").encode(y="y:Q"))
            st.altair_chart((rule + line).properties(height=200).configure_view(stroke=None), width="stretch")
            st.caption(f"Dashed line: the {latest['threshold']:.0%} level where the risk becomes Elevated.")
        st.dataframe(h[["#", "time", "Estimate", "level"]].rename(
            columns={"time": "Date", "Estimate": "Estimate (%)", "level": "Risk"}).iloc[::-1],
            hide_index=True, width="stretch")

st.write("")
ui.disclaimer()
ui.footer()
