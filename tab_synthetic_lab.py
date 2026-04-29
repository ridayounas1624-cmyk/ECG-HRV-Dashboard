"""Tab 6 — Synthetic ECG Lab"""
import streamlit as st
import numpy as np
from src.utils import COLORS, medical_fig
from src.synthetic_ecg import generate_synthetic_ecg
from src.preprocessing import full_preprocessing_pipeline
from src.pan_tompkins import pan_tompkins_detector, extract_rr_intervals
from src.hrv_time_domain import compute_time_domain
from ui.components import section_header, metric_card, insight_box


def render(config):
    section_header("Synthetic ECG Lab", "Generate, inject noise, and validate the full pipeline", "🧪")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown(f"<div style='color:{COLORS['primary']};font-weight:600;font-size:0.85rem'>⚙️ GENERATOR CONTROLS</div>", unsafe_allow_html=True)
        duration = st.slider("Duration (s)", 5, 120, 30, key="syn_dur")
        heart_rate = st.slider("Heart Rate (bpm)", 40, 180, 72, key="syn_hr")
        syn_fs = st.selectbox("Sampling Rate", [250, 500, 1000], index=1, key="syn_fs")
        st.markdown(f"<div style='color:{COLORS['warning']};font-weight:600;font-size:0.85rem;margin-top:12px'>🔊 NOISE INJECTION</div>", unsafe_allow_html=True)
        noise = st.slider("Gaussian Noise", 0.0, 0.5, 0.05, 0.01, key="syn_noise")
        drift = st.slider("Baseline Drift", 0.0, 1.0, 0.1, 0.05, key="syn_drift")
        powerline = st.slider("Powerline (50Hz)", 0.0, 0.5, 0.0, 0.05, key="syn_pl")
        motion = st.slider("Motion Artifacts", 0.0, 1.0, 0.0, 0.1, key="syn_motion")
        arrhythmia = st.checkbox("Inject Arrhythmia (PVC)", key="syn_arr")

        generate = st.button("🚀 Generate & Validate", use_container_width=True, type="primary")

    with col2:
        if generate or st.session_state.get("syn_generated"):
            with st.spinner("Generating synthetic ECG..."):
                result = generate_synthetic_ecg(
                    duration=duration, fs=syn_fs, heart_rate=heart_rate,
                    noise_level=noise, baseline_drift=drift,
                    powerline_noise=powerline, motion_artifact=motion,
                    arrhythmia=arrhythmia
                )
                st.session_state["syn_generated"] = True

            t = np.arange(len(result["noisy"])) / syn_fs

            # Clean vs Noisy
            fig = medical_fig("Synthetic ECG — Clean vs Noisy", height=350)
            fig.add_scatter(x=t, y=result["clean"], mode="lines", name="Clean",
                          line=dict(color=COLORS["success"], width=1), opacity=0.7)
            fig.add_scatter(x=t, y=result["noisy"], mode="lines", name="Noisy",
                          line=dict(color=COLORS["danger"], width=0.8), opacity=0.7)
            fig.update_layout(xaxis_title="Time (s)", yaxis_title="Amplitude")
            st.plotly_chart(fig, use_container_width=True)

            # Run full pipeline validation
            with st.spinner("Running validation pipeline..."):
                prep = full_preprocessing_pipeline(result["noisy"], syn_fs,
                                                    use_wavelet=config.get("use_wavelet", True))
                det = pan_tompkins_detector(prep["final_clean"], syn_fs)
                rr = det["rr_intervals"]
                tm = compute_time_domain(rr)

            # Filtered result
            fig2 = medical_fig("After Preprocessing", height=300)
            fig2.add_scatter(x=t[:len(prep["final_clean"])], y=prep["final_clean"],
                           mode="lines", line=dict(color=COLORS["ecg_filtered"], width=1),
                           name="Filtered")
            if len(det["r_peaks"]) > 0:
                rp = det["r_peaks"]
                fig2.add_scatter(x=t[rp], y=prep["final_clean"][rp], mode="markers",
                               marker=dict(color=COLORS["rpeak"], size=6, symbol="triangle-up"),
                               name=f"R-Peaks ({len(rp)})")
            fig2.update_layout(xaxis_title="Time (s)", yaxis_title="Amplitude")
            st.plotly_chart(fig2, use_container_width=True)

            # Validation metrics
            expected_beats = int(duration * heart_rate / 60)
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                metric_card("Expected Beats", expected_beats, "", color=COLORS["primary"])
            with c2:
                metric_card("Detected Beats", det["n_peaks"], "", color=COLORS["success"])
            with c3:
                metric_card("SNR Improvement", prep["snr_improvement"], "dB", color=COLORS["warning"])
            with c4:
                if "error" not in tm:
                    metric_card("Mean HR", tm["mean_hr"], "bpm", color=COLORS["danger"])
                else:
                    metric_card("Mean HR", 0, "bpm", color=COLORS["danger"])

            # Assessment
            if det["n_peaks"] > 0:
                accuracy = min(det["n_peaks"], expected_beats) / max(det["n_peaks"], expected_beats) * 100
                if accuracy > 90:
                    insight_box("success", f"Detection accuracy: {accuracy:.1f}% — Excellent pipeline performance.")
                elif accuracy > 75:
                    insight_box("warning", f"Detection accuracy: {accuracy:.1f}% — Acceptable with some deviation.")
                else:
                    insight_box("danger", f"Detection accuracy: {accuracy:.1f}% — Poor detection, check noise levels.")
