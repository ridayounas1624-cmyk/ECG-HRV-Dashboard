"""
Frequency-Domain HRV Engine — Phase 3b
Welch PSD analysis with VLF/LF/HF band decomposition.
"""
import numpy as np
from scipy.signal import welch
from scipy.interpolate import interp1d


# Standard HRV frequency bands
BANDS = {
    "VLF": (0.003, 0.04),
    "LF":  (0.04, 0.15),
    "HF":  (0.15, 0.40),
}


def compute_frequency_domain(rr_intervals, fs_resample=4.0):
    """
    Compute frequency-domain HRV via Welch PSD.
    RR intervals resampled at fs_resample Hz using cubic spline.
    """
    rr = np.array(rr_intervals, dtype=float)
    if len(rr) < 10:
        return {"error": "Need at least 10 RR intervals"}

    # Create time axis from cumulative RR
    t_rr = np.cumsum(rr) / 1000.0  # seconds
    t_rr = t_rr - t_rr[0]

    # Uniform resampling via cubic spline interpolation
    t_uniform = np.arange(t_rr[0], t_rr[-1], 1.0 / fs_resample)
    interp_func = interp1d(t_rr, rr, kind="cubic", fill_value="extrapolate")
    rr_uniform = interp_func(t_uniform)

    # Remove mean (detrend)
    rr_uniform = rr_uniform - np.mean(rr_uniform)

    # Welch PSD
    nperseg = min(256, len(rr_uniform))
    freqs, psd = welch(rr_uniform, fs=fs_resample, nperseg=nperseg,
                       noverlap=nperseg // 2, nfft=1024)

    # Band power computation
    def band_power(f, p, fmin, fmax):
        mask = (f >= fmin) & (f <= fmax)
        if np.sum(mask) == 0:
            return 0.0
        # NumPy 2.0 compatibility: use np.trapezoid if available, else fallback to np.trapz
        if hasattr(np, 'trapezoid'):
            return float(np.trapezoid(p[mask], f[mask]))
        else:
            return float(np.trapz(p[mask], f[mask]))

    vlf = band_power(freqs, psd, *BANDS["VLF"])
    lf = band_power(freqs, psd, *BANDS["LF"])
    hf = band_power(freqs, psd, *BANDS["HF"])
    total = vlf + lf + hf

    lf_norm = (lf / (lf + hf) * 100) if (lf + hf) > 0 else 0
    hf_norm = (hf / (lf + hf) * 100) if (lf + hf) > 0 else 0
    lf_hf = (lf / hf) if hf > 0 else float("inf")

    return {
        "freqs": freqs,
        "psd": psd,
        "vlf_power": vlf,
        "lf_power": lf,
        "hf_power": hf,
        "total_power": total,
        "lf_norm": lf_norm,
        "hf_norm": hf_norm,
        "lf_hf_ratio": lf_hf,
        "bands": BANDS,
    }
