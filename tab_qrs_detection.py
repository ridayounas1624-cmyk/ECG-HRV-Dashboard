"""Tab 2 — QRS Detection Engine"""
import streamlit as st
import numpy as np
from src.utils import COLORS, medical_fig
from ui.components import section_header, metric_card, pipeline_stage_indicator


def render(ecg_signal, detection_results, fs):
    section_header("QRS Detection Engine", "Pan-Tompkins R-peak detection pipeline", "💓")

    pipeline_stage_indicator(
        ["Differentiate", "Square", "Integrate", "Threshold", "Detect", "Searchback", "Extract RR"],
        "Extract RR"
    )

    r_peaks = detection_results["r_peaks"]
    rr = detection_results["rr_intervals"]
    t = np.arange(len(ecg_signal)) / fs

    # ECG with R-peaks annotated
    fig = medical_fig("ECG with Detected R-Peaks", height=400)
    fig.add_scatter(x=t, y=ecg_signal, mode="lines", name="ECG",
                    line=dict(color=COLORS["ecg_line"], width=1))
    if len(r_peaks) > 0:
        fig.add_scatter(x=t[r_peaks], y=ecg_signal[r_peaks], mode="markers",
                        name=f"R-Peaks ({len(r_peaks)})",
                        marker=dict(color=COLORS["rpeak"], size=8, symbol="triangle-up",
                                   line=dict(width=1, color=COLORS["danger"])))
    fig.update_layout(xaxis_title="Time (s)", yaxis_title="Amplitude",
                      xaxis=dict(rangeslider=dict(visible=True, thickness=0.05)))
    st.plotly_chart(fig, use_container_width=True)

    # Metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("R-Peaks", len(r_peaks), "detected", color=COLORS["danger"])
    with c2:
        mean_rr = np.mean(rr) if len(rr) > 0 else 0
        metric_card("Mean RR", mean_rr, "ms", color=COLORS["primary"])
    with c3:
        mean_hr = 60000 / mean_rr if mean_rr > 0 else 0
        metric_card("Mean HR", mean_hr, "bpm", color=COLORS["success"])
    with c4:
        metric_card("Duration", len(ecg_signal) / fs, "sec", color=COLORS["secondary"])

    # Pipeline stages visualization
    st.markdown("<br>", unsafe_allow_html=True)
    section_header("Detection Pipeline Stages", "Internal Pan-Tompkins processing stages")

    t_short = t[:min(len(t), int(3 * fs))]
    n = len(t_short)

    stages_data = [
        ("Differentiated", detection_results["differentiated"][:n]),
        ("Squared", detection_results["squared"][:n]),
        ("Integrated", detection_results["integrated"][:n]),
    ]

    for name, data in stages_data:
        fig_s = medical_fig(name, height=200)
        fig_s.add_scatter(x=t_short, y=data, mode="lines",
                         line=dict(color=COLORS["secondary"], width=1), showlegend=False)
        fig_s.update_layout(xaxis_title="Time (s)", yaxis_title="Amplitude",
                           margin=dict(l=50, r=20, t=35, b=30))
        st.plotly_chart(fig_s, use_container_width=True)
