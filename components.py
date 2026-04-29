"""
Reusable UI components — metric cards, gauges, alerts, disclaimer.
"""
import streamlit as st
from src.utils import COLORS, DISCLAIMER


def metric_card(label, value, unit="", delta=None, color=None):
    """Render a glowing metric card."""
    if color is None:
        color = COLORS["primary"]
    delta_html = ""
    if delta is not None:
        d_color = COLORS["success"] if delta >= 0 else COLORS["danger"]
        arrow = "▲" if delta >= 0 else "▼"
        delta_html = f'<div style="color:{d_color};font-size:0.8rem;margin-top:2px">{arrow} {abs(delta):.1f}</div>'

    if isinstance(value, float):
        val_str = f"{value:.2f}"
    else:
        val_str = str(value)

    st.markdown(f"""
    <div style="
        background: {COLORS['card']};
        border: 1px solid {color}33;
        border-radius: 12px;
        padding: 18px 16px;
        text-align: center;
        box-shadow: 0 0 15px {color}15;
        transition: all 0.3s ease;
    ">
        <div style="color:{COLORS['text_dim']};font-size:0.75rem;text-transform:uppercase;
                     letter-spacing:1px;margin-bottom:6px">{label}</div>
        <div style="color:{color};font-size:1.8rem;font-weight:700;line-height:1.1">{val_str}</div>
        <div style="color:{COLORS['text_dim']};font-size:0.8rem;margin-top:2px">{unit}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


def section_header(title, subtitle="", icon=""):
    """Render a styled section header."""
    st.markdown(f"""
    <div style="margin:24px 0 16px 0">
        <h2 style="color:{COLORS['primary']};margin:0;font-size:1.4rem;font-weight:600">
            {icon} {title}
        </h2>
        <p style="color:{COLORS['text_dim']};margin:4px 0 0 0;font-size:0.9rem">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def insight_box(level, message):
    """Render a clinical insight alert box."""
    color_map = {
        "success": COLORS["success"],
        "info": COLORS["primary"],
        "warning": COLORS["warning"],
        "danger": COLORS["danger"],
    }
    icon_map = {
        "success": "✅",
        "info": "ℹ️",
        "warning": "⚠️",
        "danger": "🔴",
    }
    c = color_map.get(level, COLORS["text"])
    icon = icon_map.get(level, "•")
    st.markdown(f"""
    <div style="
        background: {c}10;
        border-left: 3px solid {c};
        border-radius: 0 8px 8px 0;
        padding: 10px 14px;
        margin: 6px 0;
        color: {COLORS['text']};
        font-size: 0.9rem;
    ">{icon} {message}</div>
    """, unsafe_allow_html=True)


def disclaimer_banner():
    """Show the mandatory educational disclaimer."""
    st.markdown(f"""
    <div style="
        background: {COLORS['danger']}15;
        border: 1px solid {COLORS['danger']}40;
        border-radius: 8px;
        padding: 10px 16px;
        text-align: center;
        color: {COLORS['warning']};
        font-size: 0.85rem;
        font-weight: 500;
        margin: 10px 0;
    ">{DISCLAIMER}</div>
    """, unsafe_allow_html=True)


def autonomic_seesaw(lf_hf_ratio, lf_norm, hf_norm):
    """Render the Autonomic See-Saw visualization."""
    # Clamp ratio for display
    ratio_display = min(lf_hf_ratio, 10.0)
    lf_pct = min(lf_norm, 100)
    hf_pct = min(hf_norm, 100)

    st.markdown(f"""
    <div style="background:{COLORS['card']};border-radius:12px;padding:20px;
                border:1px solid {COLORS['card_border']};margin:10px 0">
        <div style="text-align:center;color:{COLORS['primary']};font-size:1rem;
                    font-weight:600;margin-bottom:16px">⚖️ Autonomic See-Saw</div>
        <div style="display:flex;align-items:center;justify-content:space-between;margin:10px 0">
            <div style="text-align:center;flex:1">
                <div style="color:{COLORS['sympathetic']};font-size:0.75rem;
                            text-transform:uppercase;letter-spacing:1px">Sympathetic</div>
                <div style="color:{COLORS['sympathetic']};font-size:1.6rem;font-weight:700">{lf_pct:.1f}%</div>
                <div style="color:{COLORS['text_dim']};font-size:0.75rem">LF normalized</div>
            </div>
            <div style="text-align:center;flex:0.8">
                <div style="color:{COLORS['primary']};font-size:0.75rem;
                            text-transform:uppercase;letter-spacing:1px">LF/HF Ratio</div>
                <div style="color:{COLORS['primary']};font-size:2rem;font-weight:700">{lf_hf_ratio:.2f}</div>
            </div>
            <div style="text-align:center;flex:1">
                <div style="color:{COLORS['parasympathetic']};font-size:0.75rem;
                            text-transform:uppercase;letter-spacing:1px">Parasympathetic</div>
                <div style="color:{COLORS['parasympathetic']};font-size:1.6rem;font-weight:700">{hf_pct:.1f}%</div>
                <div style="color:{COLORS['text_dim']};font-size:0.75rem">HF normalized</div>
            </div>
        </div>
        <div style="background:{COLORS['bg']};border-radius:6px;height:12px;margin:14px 0 6px 0;
                    overflow:hidden;display:flex">
            <div style="width:{lf_pct}%;background:linear-gradient(90deg,{COLORS['sympathetic']},{COLORS['warning']});
                        height:100%;transition:width 0.5s"></div>
            <div style="width:{hf_pct}%;background:linear-gradient(90deg,{COLORS['success']},{COLORS['parasympathetic']});
                        height:100%;transition:width 0.5s"></div>
        </div>
        <div style="display:flex;justify-content:space-between;font-size:0.7rem;color:{COLORS['text_dim']}">
            <span>Stress / Fight-Flight</span><span>Calm / Rest-Digest</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def pipeline_stage_indicator(stages, current_stage=""):
    """Show pipeline progression indicator."""
    html = '<div style="display:flex;align-items:center;gap:4px;margin:10px 0;flex-wrap:wrap">'
    for s in stages:
        active = s == current_stage
        bg = COLORS["primary"] if active else COLORS["card"]
        tc = COLORS["bg"] if active else COLORS["text_dim"]
        border = COLORS["primary"] if active else COLORS["card_border"]
        html += f'<div style="background:{bg};color:{tc};padding:4px 10px;border-radius:20px;font-size:0.7rem;border:1px solid {border}">{s}</div>'
        if s != stages[-1]:
            html += f'<div style="color:{COLORS["text_dim"]}">→</div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)
