"""Tab 5 — Nonlinear HRV Analysis"""
import streamlit as st
import numpy as np
from src.utils import COLORS, medical_fig
from src.interpretation import interpret_nonlinear
from ui.components import section_header, metric_card, insight_box


def render(rr_intervals, poincare_res, entropy_res, dfa_res):
    section_header("Nonlinear HRV Analysis", "Poincaré plot, Sample Entropy & DFA", "🌀")

    if poincare_res and "error" not in poincare_res:
        # Metrics row
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            metric_card("SD1", poincare_res["sd1"], "ms", color=COLORS["primary"])
        with c2:
            metric_card("SD2", poincare_res["sd2"], "ms", color=COLORS["secondary"])
        with c3:
            metric_card("SD1/SD2", poincare_res["sd1_sd2_ratio"], "", color=COLORS["success"])
        with c4:
            se = entropy_res.get("sample_entropy", float("nan")) if entropy_res else float("nan")
            metric_card("SampEn", se if se == se else 0, "", color=COLORS["warning"])

        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        # Poincaré Plot
        with col1:
            section_header("Poincaré Plot", "RR(n) vs RR(n+1) with fitted ellipse")
            fig_p = medical_fig("", height=420)
            fig_p.add_scatter(
                x=poincare_res["rr_n"], y=poincare_res["rr_n1"],
                mode="markers", name="RR Pairs",
                marker=dict(color=COLORS["poincare_dot"], size=5, opacity=0.6,
                           line=dict(width=0.5, color=COLORS["secondary"]))
            )
            # Identity line
            rr_min = min(np.min(poincare_res["rr_n"]), np.min(poincare_res["rr_n1"]))
            rr_max = max(np.max(poincare_res["rr_n"]), np.max(poincare_res["rr_n1"]))
            fig_p.add_scatter(x=[rr_min, rr_max], y=[rr_min, rr_max],
                            mode="lines", line=dict(color=COLORS["text_dim"], dash="dash", width=1),
                            name="Identity", showlegend=False)

            # Ellipse
            theta = np.linspace(0, 2 * np.pi, 100)
            cx, cy = poincare_res["center_x"], poincare_res["center_y"]
            sd1, sd2 = poincare_res["sd1"], poincare_res["sd2"]
            # Rotated ellipse at 45 degrees
            cos45 = np.cos(np.pi / 4)
            sin45 = np.sin(np.pi / 4)
            ex = sd2 * np.cos(theta)
            ey = sd1 * np.sin(theta)
            rx = cx + ex * cos45 - ey * sin45
            ry = cy + ex * sin45 + ey * cos45
            fig_p.add_scatter(x=rx, y=ry, mode="lines",
                            line=dict(color=COLORS["ellipse"], width=2, dash="dot"),
                            name=f"SD1={sd1:.1f} SD2={sd2:.1f}")

            fig_p.update_layout(xaxis_title="RR(n) (ms)", yaxis_title="RR(n+1) (ms)",
                               yaxis=dict(scaleanchor="x"))
            st.plotly_chart(fig_p, use_container_width=True)

        # DFA Plot
        with col2:
            section_header("Detrended Fluctuation Analysis", "Fractal scaling exponents")
            if dfa_res and len(dfa_res.get("scales", [])) > 0:
                fig_d = medical_fig("", height=420)
                log_s = dfa_res["log_scales"]
                log_f = dfa_res["log_fluctuations"]
                fig_d.add_scatter(x=log_s, y=log_f, mode="markers+lines",
                                marker=dict(color=COLORS["primary"], size=7),
                                line=dict(color=COLORS["primary"], width=1.5),
                                name="F(n)")

                # Fit lines for alpha1 and alpha2
                scales = np.array(dfa_res["scales"])
                a1 = dfa_res["alpha1"]
                a2 = dfa_res["alpha2"]

                mask1 = scales <= 16
                if np.sum(mask1) >= 2 and a1 == a1:
                    ls1 = np.array(log_s)[mask1]
                    coeffs = np.polyfit(ls1, np.array(log_f)[mask1], 1)
                    fit1 = np.polyval(coeffs, ls1)
                    fig_d.add_scatter(x=ls1.tolist(), y=fit1.tolist(), mode="lines",
                                    line=dict(color=COLORS["danger"], width=2, dash="dash"),
                                    name=f"α₁ = {a1:.3f}")

                mask2 = scales >= 16
                if np.sum(mask2) >= 2 and a2 == a2:
                    ls2 = np.array(log_s)[mask2]
                    coeffs = np.polyfit(ls2, np.array(log_f)[mask2], 1)
                    fit2 = np.polyval(coeffs, ls2)
                    fig_d.add_scatter(x=ls2.tolist(), y=fit2.tolist(), mode="lines",
                                    line=dict(color=COLORS["success"], width=2, dash="dash"),
                                    name=f"α₂ = {a2:.3f}")

                fig_d.update_layout(xaxis_title="log(Scale)", yaxis_title="log(Fluctuation)")
                st.plotly_chart(fig_d, use_container_width=True)

                # DFA metrics
                dc1, dc2 = st.columns(2)
                with dc1:
                    metric_card("α₁ (Short-term)", a1 if a1 == a1 else 0, "", color=COLORS["danger"])
                with dc2:
                    metric_card("α₂ (Long-term)", a2 if a2 == a2 else 0, "", color=COLORS["success"])
            else:
                st.info("Insufficient data for DFA analysis (need longer recording).")

    # Insights
    st.markdown("<br>", unsafe_allow_html=True)
    section_header("Nonlinear Insights", "Complexity and fractal analysis interpretation", "🔬")
    insights = interpret_nonlinear(poincare_res, entropy_res, dfa_res)
    for level, msg in insights:
        insight_box(level, msg)
