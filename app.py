"""
CardioLab — ECG + HRV Analysis Platform
Main Streamlit Application Entry Point
"""
import streamlit as st
import numpy as np
import sys, os

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.utils import COLORS, load_ecg_data, export_results_csv, export_results_json, DISCLAIMER
from src.preprocessing import full_preprocessing_pipeline
from src.pan_tompkins import pan_tompkins_detector
from src.hrv_time_domain import compute_time_domain
from src.hrv_frequency_domain import compute_frequency_domain
from src.hrv_nonlinear import poincare_analysis, sample_entropy, dfa
from src.synthetic_ecg import generate_synthetic_ecg
from ui.sidebar import render_sidebar
from ui.components import disclaimer_banner

# ── Page Config ──
st.set_page_config(
    page_title="CardioLab | ECG + HRV Analysis",
    page_icon="🫀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ──
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', system-ui, -apple-system, sans-serif;
    }}
    .stApp {{
        background-color: {COLORS['bg']};
    }}
    .stTabs [data-baseweb="tab-list"] {{
        gap: 4px;
        background: {COLORS['card']};
        border-radius: 10px;
        padding: 4px;
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 8px;
        color: {COLORS['text_dim']};
        font-weight: 500;
        font-size: 0.85rem;
        padding: 8px 16px;
    }}
    .stTabs [aria-selected="true"] {{
        background: {COLORS['primary']}20;
        color: {COLORS['primary']};
    }}
    div[data-testid="stMetric"] {{
        background: {COLORS['card']};
        border: 1px solid {COLORS['card_border']};
        border-radius: 10px;
        padding: 12px;
    }}
    .stButton > button {{
        background: linear-gradient(135deg, {COLORS['primary']}30, {COLORS['secondary']}20);
        border: 1px solid {COLORS['primary']}50;
        color: {COLORS['primary']};
        font-weight: 600;
        border-radius: 8px;
        transition: all 0.3s ease;
    }}
    .stButton > button:hover {{
        background: linear-gradient(135deg, {COLORS['primary']}50, {COLORS['secondary']}40);
        box-shadow: 0 0 20px {COLORS['primary']}30;
    }}
    .stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, {COLORS['primary']}, {COLORS['secondary']});
        color: {COLORS['bg']};
    }}
    header[data-testid="stHeader"] {{
        background: {COLORS['bg']};
    }}
    .block-container {{
        padding-top: 1.5rem;
    }}
    div[data-testid="stSidebar"] {{
        background: {COLORS['card']};
        border-right: 1px solid {COLORS['card_border']};
    }}
    .stSlider > div > div {{
        color: {COLORS['primary']};
    }}
</style>
""", unsafe_allow_html=True)

# ── Sidebar ──
config = render_sidebar()

# ── Header ──
st.markdown(f"""
<div style="text-align:center;padding:10px 0 20px 0">
    <h1 style="color:{COLORS['primary']};font-size:2.2rem;font-weight:700;margin:0;
               text-shadow:0 0 30px {COLORS['primary']}40">
        🫀 CardioLab
    </h1>
    <p style="color:{COLORS['text_dim']};font-size:1rem;margin:4px 0 0 0">
        Algorithmic Telemetry: Engineering the HRV Pipeline
    </p>
</div>
""", unsafe_allow_html=True)


# ── Data Loading ──
def load_data(config):
    """Load ECG data from upload or generate sample."""
    if config["data_source"] == "Upload ECG File" and config["uploaded_file"] is not None:
        signal, fs, meta = load_ecg_data(config["uploaded_file"])
        return signal, fs, meta
    else:
        # Generate sample ECG
        try:
            import neurokit2 as nk
            ecg = nk.ecg_simulate(duration=60, sampling_rate=config["fs"],
                                   heart_rate=72, noise=0.02, method="ecgsyn")
            signal = np.array(ecg)
        except Exception:
            from src.synthetic_ecg import generate_synthetic_ecg
            result = generate_synthetic_ecg(duration=60, fs=config["fs"],
                                            heart_rate=72, noise_level=0.02)
            signal = result["noisy"]
        meta = {"filename": "sample_ecg", "n_samples": len(signal),
                "duration_s": len(signal)/config["fs"], "fs": config["fs"]}
        return signal, config["fs"], meta


# ── Main Pipeline ──
try:
    ecg_signal, fs, metadata = load_data(config)

    # Phase 1: Preprocessing
    prep_results = full_preprocessing_pipeline(
        ecg_signal, fs,
        lowcut=config["lowcut"], highcut=config["highcut"],
        notch_freq=config["notch_freq"], use_wavelet=config["use_wavelet"],
        smooth_window=config["smooth_window"]
    )
    ecg_clean = prep_results["final_clean"]

    # Phase 2: Detection
    detection_results = pan_tompkins_detector(ecg_clean, fs)
    rr_intervals = detection_results["rr_intervals"]

    # Phase 3: HRV Analytics
    time_metrics = compute_time_domain(rr_intervals)
    freq_metrics = compute_frequency_domain(rr_intervals)
    poincare_res = poincare_analysis(rr_intervals) if len(rr_intervals) > 2 else None
    entropy_res = sample_entropy(rr_intervals, m=config["entropy_m"],
                                  r_factor=config["entropy_r"]) if len(rr_intervals) > 5 else None
    dfa_res = dfa(rr_intervals) if len(rr_intervals) > 16 else None

    # ── Tabs ──
    tabs = st.tabs([
        "📡 ECG Explorer",
        "💓 QRS Detection",
        "📈 Time-Domain",
        "🔊 Frequency Analysis",
        "🌀 Nonlinear Analysis",
        "🧪 Synthetic Lab",
        "✅ Validation",
    ])

    with tabs[0]:
        from ui.tab_ecg_explorer import render as render_ecg
        render_ecg(ecg_signal, ecg_clean, prep_results, fs)

    with tabs[1]:
        from ui.tab_qrs_detection import render as render_qrs
        render_qrs(ecg_clean, detection_results, fs)

    with tabs[2]:
        from ui.tab_time_domain import render as render_td
        render_td(rr_intervals, time_metrics)

    with tabs[3]:
        from ui.tab_frequency_domain import render as render_fd
        render_fd(freq_metrics)

    with tabs[4]:
        from ui.tab_nonlinear import render as render_nl
        render_nl(rr_intervals, poincare_res, entropy_res, dfa_res)

    with tabs[5]:
        from ui.tab_synthetic_lab import render as render_syn
        render_syn(config)

    with tabs[6]:
        from ui.tab_validation import render as render_val
        render_val(ecg_clean, detection_results, fs)

    # ── Export (in sidebar) ──
    with st.sidebar:
        st.markdown("---")
        st.markdown(f"<div style='color:{COLORS['primary']};font-weight:600;font-size:0.85rem'>💾 EXPORT</div>", unsafe_allow_html=True)

        all_results = {}
        if "error" not in time_metrics:
            all_results["time_domain"] = {k: v for k, v in time_metrics.items() if not isinstance(v, np.ndarray)}
        if "error" not in freq_metrics:
            all_results["frequency_domain"] = {
                k: v for k, v in freq_metrics.items()
                if k not in ("freqs", "psd", "bands") and not isinstance(v, np.ndarray)
            }
        if poincare_res and "error" not in poincare_res:
            all_results["nonlinear"] = {
                "sd1": poincare_res["sd1"], "sd2": poincare_res["sd2"],
                "sd1_sd2_ratio": poincare_res["sd1_sd2_ratio"]
            }
        if entropy_res:
            all_results["nonlinear"] = all_results.get("nonlinear", {})
            all_results["nonlinear"]["sample_entropy"] = entropy_res.get("sample_entropy", None)
        if dfa_res:
            all_results["nonlinear"] = all_results.get("nonlinear", {})
            all_results["nonlinear"]["alpha1"] = dfa_res.get("alpha1", None)
            all_results["nonlinear"]["alpha2"] = dfa_res.get("alpha2", None)

        col_e1, col_e2 = st.columns(2)
        with col_e1:
            csv_data = export_results_csv(all_results)
            st.download_button("📄 CSV", csv_data, "hrv_results.csv", "text/csv", use_container_width=True)
        with col_e2:
            json_data = export_results_json(all_results)
            st.download_button("📋 JSON", json_data, "hrv_results.json", "application/json", use_container_width=True)

except Exception as e:
    st.error(f"Pipeline error: {e}")
    st.info("Please upload a valid ECG file or select 'Use Sample Data' in the sidebar.")
    import traceback
    with st.expander("Debug Info"):
        st.code(traceback.format_exc())
