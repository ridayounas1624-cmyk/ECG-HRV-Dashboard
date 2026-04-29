"""
Sidebar — Dataset upload, preprocessing controls, HRV config, export.
"""
import streamlit as st
from src.utils import COLORS
from ui.components import disclaimer_banner


def render_sidebar():
    """Render the full sidebar and return configuration dict."""
    with st.sidebar:
        st.markdown(f"""
        <div style="text-align:center;padding:10px 0 6px 0">
            <div style="font-size:1.6rem;font-weight:700;color:{COLORS['primary']};
                        letter-spacing:1px">🫀 CardioLab</div>
            <div style="font-size:0.75rem;color:{COLORS['text_dim']};margin-top:2px">
                ECG + HRV Analysis Platform</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # Data Source
        st.markdown(f"<div style='color:{COLORS['primary']};font-weight:600;font-size:0.85rem'>📁 DATA SOURCE</div>", unsafe_allow_html=True)
        data_source = st.radio("Source", ["Upload ECG File", "Use Sample Data"], label_visibility="collapsed")
        uploaded_file = None
        if data_source == "Upload ECG File":
            uploaded_file = st.file_uploader("Upload ECG (CSV/TXT/DAT/MAT)", type=["csv", "txt", "dat", "mat"], label_visibility="collapsed")

        st.markdown("---")

        # Sampling Rate
        fs = st.number_input("Sampling Rate (Hz)", min_value=100, max_value=2000, value=500, step=50)

        st.markdown("---")

        # Preprocessing Controls
        st.markdown(f"<div style='color:{COLORS['primary']};font-weight:600;font-size:0.85rem'>🔧 PREPROCESSING</div>", unsafe_allow_html=True)
        lowcut = st.slider("Bandpass Low (Hz)", 0.1, 2.0, 0.5, 0.1)
        highcut = st.slider("Bandpass High (Hz)", 20.0, 100.0, 40.0, 5.0)
        notch_freq = st.selectbox("Notch Filter", [50, 60], index=0)
        use_wavelet = st.checkbox("Wavelet Denoising", value=True)
        smooth_window = st.slider("Smoothing Window", 1, 15, 3, 2)

        st.markdown("---")

        # HRV Configuration
        st.markdown(f"<div style='color:{COLORS['primary']};font-weight:600;font-size:0.85rem'>📊 HRV CONFIG</div>", unsafe_allow_html=True)
        entropy_m = st.number_input("Entropy Dim (m)", 1, 5, 2)
        entropy_r = st.slider("Entropy Tolerance (r×SD)", 0.1, 0.5, 0.2, 0.05)

        st.markdown("---")
        disclaimer_banner()

    return {
        "data_source": data_source,
        "uploaded_file": uploaded_file,
        "fs": fs,
        "lowcut": lowcut,
        "highcut": highcut,
        "notch_freq": notch_freq,
        "use_wavelet": use_wavelet,
        "smooth_window": smooth_window,
        "entropy_m": entropy_m,
        "entropy_r": entropy_r,
    }
