"""Tab 3 — Time-Domain HRV"""
import streamlit as st
import numpy as np
from src.utils import COLORS, medical_fig
from src.hrv_time_domain import get_tachogram_data, get_hr_trend
from src.interpretation import interpret_time_domain
from ui.components import section_header, metric_card, insight_box


def render(rr_intervals, time_metrics):
    section_header("Time-Domain HRV", "Statistical analysis of RR interval series", "📈")

    if "error" in time_metrics:
        st.warning(time_metrics["error"])
        return

    # Metric cards row 1
    c1, c2, c3 = st.columns(3)
    with c1:
        metric_card("Mean RR", time_metrics["mean_rr"], "ms", color=COLORS["primary"])
    with c2:
        metric_card("Mean HR", time_metrics["mean_hr"], "bpm", color=COLORS["danger"])
    with c3:
        metric_card("SDNN", time_metrics["sdnn"], "ms", color=COLORS["success"])

    c4, c5, c6 = st.columns(3)
    with c4:
        metric_card("RMSSD", time_metrics["rmssd"], "ms", color=COLORS["secondary"])
    with c5:
        metric_card("NN50", time_metrics["nn50"], "count", color=COLORS["warning"])
    with c6:
        metric_card("pNN50", time_metrics["pnn50"], "%", color=COLORS["primary"])

    st.markdown("<br>", unsafe_allow_html=True)

    # Tachogram
    t_axis, rr = get_tachogram_data(rr_intervals)
    fig_tacho = medical_fig("Tachogram — RR Interval Series", height=350)
    fig_tacho.add_scatter(x=t_axis, y=rr, mode="lines+markers",
                          line=dict(color=COLORS["primary"], width=1.5),
                          marker=dict(size=3, color=COLORS["primary"]),
                          name="RR Intervals")
    fig_tacho.add_hline(y=time_metrics["mean_rr"], line_dash="dash",
                        line_color=COLORS["warning"], annotation_text="Mean RR")
    fig_tacho.update_layout(xaxis_title="Time (s)", yaxis_title="RR Interval (ms)")
    st.plotly_chart(fig_tacho, use_container_width=True)

    col1, col2 = st.columns(2)

    # RR Histogram
    with col1:
        fig_hist = medical_fig("RR Interval Distribution", height=320)
        fig_hist.add_histogram(x=rr, nbinsx=30, marker_color=COLORS["secondary"],
                               opacity=0.8, name="RR Distribution")
        fig_hist.update_layout(xaxis_title="RR Interval (ms)", yaxis_title="Count")
        st.plotly_chart(fig_hist, use_container_width=True)

    # HR Trend
    with col2:
        t_hr, hr = get_hr_trend(rr_intervals)
        fig_hr = medical_fig("Heart Rate Trend", height=320)
        fig_hr.add_scatter(x=t_hr, y=hr, mode="lines",
                          line=dict(color=COLORS["danger"], width=1.5), name="HR")
        fig_hr.update_layout(xaxis_title="Time (s)", yaxis_title="Heart Rate (bpm)")
        st.plotly_chart(fig_hr, use_container_width=True)

    # Clinical insights
    section_header("Clinical Insights", "Physiological interpretation", "🔬")
    insights = interpret_time_domain(time_metrics)
    for level, msg in insights:
        insight_box(level, msg)
