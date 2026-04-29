"""
Shared utilities, constants, color palettes, and Plotly theme for the
ECG + HRV Analysis Platform.
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import json, csv, io

# ──────────────────────────────────────────────
# Medical telemetry color palette
# ──────────────────────────────────────────────
COLORS = {
    "bg":           "#0a0e17",
    "card":         "#111827",
    "card_border":  "rgba(0,212,255,0.15)",
    "primary":      "#00d4ff",
    "secondary":    "#a855f7",
    "success":      "#22c55e",
    "warning":      "#f59e0b",
    "danger":       "#ef4444",
    "text":         "#e2e8f0",
    "text_dim":     "#94a3b8",
    "grid":         "rgba(255,255,255,0.05)",
    "ecg_line":     "#00d4ff",
    "ecg_filtered": "#22c55e",
    "rpeak":        "#ef4444",
    "vlf":          "#6366f1",
    "lf":           "#f59e0b",
    "hf":           "#22c55e",
    "sympathetic":  "#ef4444",
    "parasympathetic": "#22c55e",
    "poincare_dot": "#a855f7",
    "ellipse":      "#00d4ff",
}

# ──────────────────────────────────────────────
# Plotly dark medical layout template
# ──────────────────────────────────────────────
MEDICAL_LAYOUT = dict(
    paper_bgcolor=COLORS["bg"],
    plot_bgcolor=COLORS["bg"],
    font=dict(family="Inter, system-ui, sans-serif", color=COLORS["text"], size=12),
    xaxis=dict(
        gridcolor=COLORS["grid"],
        zerolinecolor=COLORS["grid"],
        showgrid=True,
        gridwidth=1,
    ),
    yaxis=dict(
        gridcolor=COLORS["grid"],
        zerolinecolor=COLORS["grid"],
        showgrid=True,
        gridwidth=1,
    ),
    margin=dict(l=50, r=30, t=50, b=40),
    hoverlabel=dict(
        bgcolor=COLORS["card"],
        font_size=12,
        font_family="Inter, system-ui, sans-serif",
        bordercolor=COLORS["primary"],
    ),
    legend=dict(
        bgcolor="rgba(17,24,39,0.8)",
        bordercolor=COLORS["card_border"],
        borderwidth=1,
        font=dict(size=11),
    ),
)


def medical_fig(title: str = "", height: int = 400, **kwargs) -> go.Figure:
    """Create a Plotly figure pre-styled with the medical telemetry theme."""
    layout = {**MEDICAL_LAYOUT, "title": dict(text=title, font=dict(size=16, color=COLORS["primary"])), "height": height}
    layout.update(kwargs)
    return go.Figure(layout=layout)


# ──────────────────────────────────────────────
# Data loading helpers
# ──────────────────────────────────────────────
import scipy.io

def load_ecg_data(uploaded_file) -> tuple:
    """
    Load ECG data from uploaded CSV, TXT, DAT, or MAT file.
    Returns (signal_array, sampling_rate, metadata_dict).
    """
    filename = getattr(uploaded_file, "name", "unknown").lower()
    fs = 500  # Default fallback
    signal = None
    df_meta = None

    try:
        # 1. Handle MATLAB (.mat) files
        if filename.endswith(".mat"):
            mat_data = scipy.io.loadmat(uploaded_file)
            # Find the largest numeric array that isn't a metadata key
            max_size = 0
            for key, val in mat_data.items():
                if not key.startswith("__") and isinstance(val, np.ndarray):
                    # Flatten or pick first column if 2D
                    if val.size > max_size:
                        max_size = val.size
                        # Handle multidimensional arrays (e.g., [N, 1] or [1, N])
                        candidate = val.flatten() if val.ndim <= 2 else val.reshape(-1)
                        if np.issubdtype(candidate.dtype, np.number):
                            signal = candidate.astype(float)
            
            if signal is None:
                raise ValueError("No numeric array found in .mat file.")
            
            metadata = {
                "filename": filename,
                "n_samples": len(signal),
                "duration_s": len(signal) / fs,
                "fs": fs,
                "format": "MATLAB",
                "keys": [k for k in mat_data.keys() if not k.startswith("__")]
            }
            return signal, fs, metadata

        # 2. Handle Binary/Text DAT (.dat) files
        elif filename.endswith(".dat"):
            # Try as text first
            try:
                uploaded_file.seek(0)
                content = uploaded_file.read().decode("utf-8")
                df = pd.read_csv(io.StringIO(content), sep=None, engine="python")
                signal, fs, df_meta = _extract_signal_from_df(df)
            except Exception:
                # Fallback: Read as raw binary (float64 or int16)
                uploaded_file.seek(0)
                raw_bytes = uploaded_file.read()
                # Try float64
                signal = np.frombuffer(raw_bytes, dtype=np.float64)
                if len(signal) < 100: # Too short? maybe int16
                    signal = np.frombuffer(raw_bytes, dtype=np.int16)
                signal = signal.astype(float)
            
            if signal is None or len(signal) == 0:
                raise ValueError("Could not parse .dat file as text or binary signal.")

            metadata = {
                "filename": filename,
                "n_samples": len(signal),
                "duration_s": len(signal) / fs,
                "fs": fs,
                "format": "DAT (Binary/Text)"
            }
            return signal, fs, metadata

        # 3. Handle CSV/TXT files
        else:
            uploaded_file.seek(0)
            content = uploaded_file.read().decode("utf-8")
            # Auto-detect separator
            try:
                df = pd.read_csv(io.StringIO(content), sep=None, engine="python")
            except Exception:
                df = pd.read_csv(io.StringIO(content), sep=r"\s+", header=None)
            
            signal, fs, df_meta = _extract_signal_from_df(df)
            
            metadata = {
                "filename": filename,
                "n_samples": len(signal),
                "duration_s": len(signal) / fs,
                "fs": fs,
                "format": "CSV/TXT",
                "columns": df_meta
            }
            return signal, fs, metadata

    except Exception as e:
        raise ValueError(f"Failed to load ECG data: {e}")

def _extract_signal_from_df(df):
    """Internal helper to extract signal and fs from a DataFrame."""
    signal = None
    fs = 500
    col_names_lower = [str(c).lower().strip() for c in df.columns]

    # Look for sampling rate
    for c in col_names_lower:
        if "fs" in c or "sampling" in c or "rate" in c:
            try:
                fs_val = df.iloc[0][df.columns[col_names_lower.index(c)]]
                fs = int(float(fs_val))
            except (ValueError, IndexError):
                pass

    # Find ECG signal column
    ecg_keywords = ["ecg", "signal", "ekg", "lead", "raw", "v1", "ii", "mlii", "val"]
    for kw in ecg_keywords:
        for i, c in enumerate(col_names_lower):
            if kw in c:
                signal = df.iloc[:, i].values.astype(float)
                break
        if signal is not None: break

    # Fallback: use first numeric column with enough data
    if signal is None:
        for col in df.columns:
            vals = pd.to_numeric(df[col], errors="coerce")
            if vals.notna().sum() > 10:
                signal = vals.dropna().values.astype(float)
                break
    
    if signal is None:
        raise ValueError("Could not find a numeric signal column.")
    
    return signal, fs, list(df.columns)


# ──────────────────────────────────────────────
# Export helpers
# ──────────────────────────────────────────────
def export_results_csv(results: dict) -> str:
    """Export HRV results dict to CSV string."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Metric", "Value", "Unit"])
    for key, val in results.items():
        if isinstance(val, dict):
            for sub_key, sub_val in val.items():
                unit = _get_unit(sub_key)
                writer.writerow([f"{key} — {sub_key}", f"{sub_val:.4f}" if isinstance(sub_val, float) else str(sub_val), unit])
        else:
            unit = _get_unit(key)
            writer.writerow([key, f"{val:.4f}" if isinstance(val, float) else str(val), unit])
    return output.getvalue()


def export_results_json(results: dict) -> str:
    """Export HRV results dict to JSON string."""
    def _convert(obj):
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating,)):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return obj

    return json.dumps(results, indent=2, default=_convert)


def _get_unit(metric_name: str) -> str:
    """Return the physiological unit for a given metric name."""
    units = {
        "mean_rr": "ms", "sdnn": "ms", "rmssd": "ms", "mean_hr": "bpm",
        "nn50": "count", "pnn50": "%", "lf_power": "ms²", "hf_power": "ms²",
        "vlf_power": "ms²", "total_power": "ms²", "lf_hf_ratio": "",
        "lf_norm": "n.u.", "hf_norm": "n.u.", "sd1": "ms", "sd2": "ms",
        "sample_entropy": "", "alpha1": "", "alpha2": "",
    }
    for key, unit in units.items():
        if key in metric_name.lower():
            return unit
    return ""


def hex_to_rgba(hex_color: str, alpha: float = 1.0) -> str:
    """Convert hex color (#RRGGBB) to rgba(r, g, b, alpha) for Plotly compatibility."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 3:
        rgb = tuple(int(hex_color[i:i+1], 16) * 17 for i in range(0, 3))
    elif len(hex_color) == 6:
        rgb = tuple(int(hex_color[i:i+2], 16) for i in range(0, 6, 2))
    else:
        rgb = tuple(int(hex_color[i:i+2], 16) for i in range(0, 6, 2))
    return f"rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, {alpha})"


# ──────────────────────────────────────────────
# Disclaimer
# ──────────────────────────────────────────────
DISCLAIMER = "⚠️ FOR EDUCATIONAL PURPOSES ONLY — NOT FOR CLINICAL DIAGNOSIS."
