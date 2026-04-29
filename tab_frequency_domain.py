"""Tab 4 — Frequency-Domain HRV Analysis"""
import streamlit as st
import numpy as np
from src.utils import COLORS, medical_fig, hex_to_rgba
from src.interpretation import interpret_frequency_domain, get_autonomic_state
from ui.components import section_header, metric_card, insight_box, autonomic_seesaw
import plotly.graph_objects as go


def render(freq_results):
    section_header("Frequency-Domain HRV", "Power spectral density & autonomic balance", "🔊")

    if "error" in freq_results:
        st.warning(freq_results["error"])
        return

    # Metric cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("LF Power", freq_results["lf_power"], "ms²", color=COLORS["lf"])
    with c2:
        metric_card("HF Power", freq_results["hf_power"], "ms²", color=COLORS["hf"])
    with c3:
        metric_card("LF/HF Ratio", freq_results["lf_hf_ratio"], "", color=COLORS["primary"])
    with c4:
        metric_card("Total Power", freq_results["total_power"], "ms²", color=COLORS["secondary"])

    st.markdown("<br>", unsafe_allow_html=True)

    # PSD Plot with shaded bands
    freqs = freq_results["freqs"]
    psd = freq_results["psd"]
    bands = freq_results["bands"]

    fig_psd = medical_fig("Power Spectral Density (Welch)", height=420)

    # Shade frequency bands
    band_colors = {"VLF": COLORS["vlf"], "LF": COLORS["lf"], "HF": COLORS["hf"]}
    for band_name, (f_low, f_high) in bands.items():
        mask = (freqs >= f_low) & (freqs <= f_high)
        if np.any(mask):
            fig_psd.add_scatter(
                x=np.concatenate([freqs[mask], freqs[mask][::-1]]),
                y=np.concatenate([psd[mask], np.zeros(np.sum(mask))]),
                fill="toself", fillcolor=hex_to_rgba(band_colors[band_name], 0.3),
                line=dict(width=0), name=f"{band_name} ({f_low}-{f_high} Hz)",
                hoverinfo="name"
            )

    fig_psd.add_scatter(x=freqs, y=psd, mode="lines",
                        line=dict(color=COLORS["primary"], width=2), name="PSD")
    fig_psd.update_layout(xaxis_title="Frequency (Hz)", yaxis_title="Power (ms²/Hz)",
                          xaxis=dict(range=[0, 0.5]))
    st.plotly_chart(fig_psd, use_container_width=True)

    col1, col2 = st.columns(2)

    # Autonomic See-Saw
    with col1:
        autonomic_seesaw(freq_results["lf_hf_ratio"],
                        freq_results["lf_norm"], freq_results["hf_norm"])

    # Power distribution pie
    with col2:
        fig_pie = medical_fig("Power Distribution", height=350)
        fig_pie.add_pie(
            labels=["VLF", "LF", "HF"],
            values=[freq_results["vlf_power"], freq_results["lf_power"], freq_results["hf_power"]],
            marker=dict(colors=[COLORS["vlf"], COLORS["lf"], COLORS["hf"]]),
            hole=0.5,
            textinfo="label+percent",
            textfont=dict(color=COLORS["text"]),
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    # Autonomic state badge
    state, level = get_autonomic_state(freq_results["lf_hf_ratio"])
    color_map = {"success": COLORS["success"], "warning": COLORS["warning"],
                 "danger": COLORS["danger"], "info": COLORS["primary"]}
    badge_color = color_map.get(level, COLORS["primary"])
    st.markdown(f"""
    <div style="text-align:center;margin:15px 0">
        <span style="background:{badge_color}20;color:{badge_color};padding:8px 24px;
                     border-radius:20px;font-weight:600;border:1px solid {badge_color}40;
                     font-size:1rem">🧠 Autonomic State: {state}</span>
    </div>
    """, unsafe_allow_html=True)

    # Insights
    section_header("Physiological Interpretation", "Autonomic nervous system assessment", "🔬")
    insights = interpret_frequency_domain(freq_results)
    for level, msg in insights:
        insight_box(level, msg)
