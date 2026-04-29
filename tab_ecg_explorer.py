"""Tab 1 — ECG Signal Explorer"""
import streamlit as st
import numpy as np
from src.utils import COLORS, medical_fig
from ui.components import section_header, metric_card, pipeline_stage_indicator
from src.preprocessing import estimate_snr_improvement


def render(ecg_raw, ecg_filtered, prep_results, fs):
    section_header("ECG Signal Explorer", "Raw vs processed signal comparison", "📡")

    stages = ["Raw ECG", "Baseline Removed", "Notch Filtered", "Bandpass", "Denoised", "Normalized"]
    pipeline_stage_indicator(stages, "Normalized")

    # Time axis
    t = np.arange(len(ecg_raw)) / fs

    # Main ECG overlay plot
    fig = medical_fig("ECG Signal — Raw vs Filtered", height=420)
    fig.add_scatter(x=t, y=ecg_raw, mode="lines", name="Raw ECG",
                    line=dict(color=COLORS["text_dim"], width=0.8), opacity=0.5)
    fig.add_scatter(x=t, y=ecg_filtered, mode="lines", name="Filtered ECG",
                    line=dict(color=COLORS["ecg_filtered"], width=1.2))
    fig.update_layout(xaxis_title="Time (s)", yaxis_title="Amplitude",
                      xaxis=dict(rangeslider=dict(visible=True, thickness=0.05)))
    st.plotly_chart(fig, use_container_width=True)

    # Metrics row
    snr = prep_results.get("snr_improvement", 0)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("SNR Improvement", snr, "dB", color=COLORS["success"])
    with c2:
        metric_card("Duration", len(ecg_raw) / fs, "seconds", color=COLORS["primary"])
    with c3:
        metric_card("Samples", len(ecg_raw), "", color=COLORS["secondary"])
    with c4:
        metric_card("Sample Rate", fs, "Hz", color=COLORS["primary"])

    # Preprocessing stages comparison
    st.markdown("<br>", unsafe_allow_html=True)
    section_header("Preprocessing Stages", "Step-by-step signal transformation")

    stage_keys = [("raw", "Raw ECG"), ("baseline_removed", "Baseline Removed"),
                  ("bandpass_filtered", "Bandpass Filtered")]
    if "wavelet_denoised" in prep_results:
        stage_keys.append(("wavelet_denoised", "Wavelet Denoised"))

    fig2 = medical_fig("Preprocessing Pipeline Stages", height=500)
    offsets = np.linspace(0, -3 * len(stage_keys), len(stage_keys))
    for i, (key, name) in enumerate(stage_keys):
        if key in prep_results:
            sig = prep_results[key]
            # Normalize for display
            sig_norm = (sig - np.mean(sig)) / (np.std(sig) + 1e-10) + offsets[i]
            fig2.add_scatter(x=t[:min(len(sig_norm), int(5*fs))],
                           y=sig_norm[:min(len(sig_norm), int(5*fs))],
                           mode="lines", name=name,
                           line=dict(width=1))
    fig2.update_layout(xaxis_title="Time (s)", yaxis_title="Amplitude (stacked)",
                       showlegend=True)
    st.plotly_chart(fig2, use_container_width=True)
