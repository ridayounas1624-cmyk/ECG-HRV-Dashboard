"""Tab 7 — Validation Console"""
import streamlit as st
import numpy as np
from src.utils import COLORS, medical_fig
from src.pan_tompkins import validate_against_neurokit
from ui.components import section_header, metric_card, insight_box


def render(ecg_signal, detection_results, fs):
    section_header("Validation Console", "Benchmark against NeuroKit2 reference", "✅")

    r_peaks = detection_results["r_peaks"]
    rr = detection_results["rr_intervals"]

    if st.button("🔬 Run NeuroKit2 Validation", type="primary", use_container_width=True):
        with st.spinner("Comparing with NeuroKit2..."):
            val = validate_against_neurokit(ecg_signal, fs)

        if "error" in val:
            st.error(val["error"])
            return

        st.session_state["validation"] = val

    val = st.session_state.get("validation")
    if val is None:
        st.info("Click the button above to run validation against NeuroKit2.")
        # Still show our detection stats
        c1, c2, c3 = st.columns(3)
        with c1:
            metric_card("Our R-Peaks", len(r_peaks), "detected", color=COLORS["primary"])
        with c2:
            metric_card("Mean RR", np.mean(rr) if len(rr) > 0 else 0, "ms", color=COLORS["success"])
        with c3:
            metric_card("Mean HR", 60000/np.mean(rr) if len(rr) > 0 else 0, "bpm", color=COLORS["danger"])
        return

    # Display validation metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Sensitivity", val["sensitivity"], "%", color=COLORS["success"])
    with c2:
        metric_card("Precision", val["precision"], "%", color=COLORS["primary"])
    with c3:
        metric_card("F1 Score", val["f1_score"], "%", color=COLORS["secondary"])
    with c4:
        metric_card("False Positive Rate", val["false_positive_rate"], "%", color=COLORS["danger"])

    st.markdown("<br>", unsafe_allow_html=True)

    c5, c6, c7 = st.columns(3)
    with c5:
        metric_card("Our Detections", val["our_count"], "", color=COLORS["primary"])
    with c6:
        metric_card("NeuroKit2 Detections", val["nk_count"], "", color=COLORS["success"])
    with c7:
        metric_card("Missed Peaks", val["missed_peaks"], "", color=COLORS["warning"])

    st.markdown("<br>", unsafe_allow_html=True)

    # Peak comparison plot
    t = np.arange(len(ecg_signal)) / fs
    fig = medical_fig("R-Peak Detection Comparison", height=400)
    fig.add_scatter(x=t, y=ecg_signal, mode="lines", name="ECG",
                    line=dict(color=COLORS["text_dim"], width=0.8), opacity=0.6)

    our_peaks = val.get("our_peaks", np.array([]))
    nk_peaks = val.get("nk_peaks", np.array([]))

    if len(our_peaks) > 0:
        fig.add_scatter(x=t[our_peaks], y=ecg_signal[our_peaks], mode="markers",
                        name="Pan-Tompkins", marker=dict(color=COLORS["primary"], size=8,
                        symbol="triangle-up"))
    if len(nk_peaks) > 0:
        valid_nk = nk_peaks[nk_peaks < len(ecg_signal)]
        fig.add_scatter(x=t[valid_nk], y=ecg_signal[valid_nk], mode="markers",
                        name="NeuroKit2", marker=dict(color=COLORS["success"], size=8,
                        symbol="triangle-down"))

    fig.update_layout(xaxis_title="Time (s)", yaxis_title="Amplitude",
                      xaxis=dict(rangeslider=dict(visible=True, thickness=0.05)))
    st.plotly_chart(fig, use_container_width=True)

    # Bland-Altman style: RR interval comparison
    if len(our_peaks) > 1 and len(nk_peaks) > 1:
        our_rr = np.diff(our_peaks) / fs * 1000
        nk_rr = np.diff(nk_peaks) / fs * 1000
        min_len = min(len(our_rr), len(nk_rr))
        if min_len > 2:
            our_rr_t = our_rr[:min_len]
            nk_rr_t = nk_rr[:min_len]
            mean_rr = (our_rr_t + nk_rr_t) / 2
            diff_rr = our_rr_t - nk_rr_t

            fig_ba = medical_fig("Bland-Altman: RR Interval Agreement", height=350)
            fig_ba.add_scatter(x=mean_rr, y=diff_rr, mode="markers",
                              marker=dict(color=COLORS["secondary"], size=5, opacity=0.7),
                              name="Difference")
            fig_ba.add_hline(y=np.mean(diff_rr), line_dash="solid",
                            line_color=COLORS["primary"],
                            annotation_text=f"Mean: {np.mean(diff_rr):.1f} ms")
            fig_ba.add_hline(y=np.mean(diff_rr) + 1.96*np.std(diff_rr),
                            line_dash="dash", line_color=COLORS["danger"],
                            annotation_text="+1.96 SD")
            fig_ba.add_hline(y=np.mean(diff_rr) - 1.96*np.std(diff_rr),
                            line_dash="dash", line_color=COLORS["danger"],
                            annotation_text="-1.96 SD")
            fig_ba.update_layout(xaxis_title="Mean RR (ms)", yaxis_title="Difference (ms)")
            st.plotly_chart(fig_ba, use_container_width=True)

    # Assessment
    if val["sensitivity"] > 95 and val["precision"] > 95:
        insight_box("success", f"Excellent detection performance — Sensitivity: {val['sensitivity']:.1f}%, Precision: {val['precision']:.1f}%")
    elif val["sensitivity"] > 85:
        insight_box("warning", f"Good detection with minor deviations — Sensitivity: {val['sensitivity']:.1f}%")
    else:
        insight_box("danger", f"Detection needs improvement — Sensitivity: {val['sensitivity']:.1f}%")
