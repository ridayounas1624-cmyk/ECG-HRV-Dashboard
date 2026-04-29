"""
Nonlinear HRV Engine — Phase 3c
Poincaré Plot, Sample Entropy, DFA
"""
import numpy as np


def poincare_analysis(rr_intervals):
    """Poincaré plot analysis: SD1, SD2, SD1/SD2 ratio."""
    rr = np.array(rr_intervals, dtype=float)
    if len(rr) < 3:
        return {"error": "Need at least 3 RR intervals"}

    rr_n = rr[:-1]
    rr_n1 = rr[1:]

    diff_rr = rr_n1 - rr_n
    sd1 = np.sqrt(0.5 * np.var(diff_rr))
    sd2 = np.sqrt(2 * np.std(rr, ddof=1)**2 - 0.5 * np.var(diff_rr))

    if sd2 < 1e-10:
        ratio = float("inf")
    else:
        ratio = sd1 / sd2

    return {
        "rr_n": rr_n,
        "rr_n1": rr_n1,
        "sd1": sd1,
        "sd2": sd2,
        "sd1_sd2_ratio": ratio,
        "center_x": np.mean(rr_n),
        "center_y": np.mean(rr_n1),
    }


def sample_entropy(rr_intervals, m=2, r_factor=0.2):
    """
    Sample Entropy: SampEn = -ln(A/B)
    m = embedding dimension, r = tolerance (r_factor * std)
    """
    rr = np.array(rr_intervals, dtype=float)
    if len(rr) < m + 2:
        return {"sample_entropy": float("nan"), "m": m, "r": 0}

    r = r_factor * np.std(rr)
    N = len(rr)

    def count_matches(dim):
        templates = np.array([rr[i:i+dim] for i in range(N - dim)])
        count = 0
        for i in range(len(templates)):
            for j in range(i + 1, len(templates)):
                if np.max(np.abs(templates[i] - templates[j])) < r:
                    count += 1
        return count

    B = count_matches(m)
    A = count_matches(m + 1)

    if B == 0 or A == 0:
        sampen = float("nan")
    else:
        sampen = -np.log(A / B)

    return {"sample_entropy": sampen, "m": m, "r": r, "A": A, "B": B}


def dfa(rr_intervals, scale_min=4, scale_max=64):
    """
    Detrended Fluctuation Analysis.
    Returns alpha1 (4-16), alpha2 (16-64), and log-log data.
    """
    rr = np.array(rr_intervals, dtype=float)
    N = len(rr)
    if N < scale_max:
        scale_max = N // 2

    # Integrate
    y = np.cumsum(rr - np.mean(rr))

    scales = []
    fluct = []
    s = scale_min
    while s <= min(scale_max, N // 4):
        scales.append(s)
        s = int(s * 1.25)
        if s == scales[-1]:
            s += 1

    if len(scales) < 4:
        return {"alpha1": float("nan"), "alpha2": float("nan"),
                "scales": [], "fluctuations": []}

    for scale in scales:
        n_segments = N // scale
        rms_values = []
        for i in range(n_segments):
            segment = y[i*scale:(i+1)*scale]
            x = np.arange(scale)
            coeffs = np.polyfit(x, segment, 1)
            trend = np.polyval(coeffs, x)
            rms_values.append(np.sqrt(np.mean((segment - trend)**2)))
        fluct.append(np.mean(rms_values))

    scales = np.array(scales, dtype=float)
    fluct = np.array(fluct, dtype=float)

    # Remove zeros
    valid = fluct > 0
    scales = scales[valid]
    fluct = fluct[valid]

    if len(scales) < 4:
        return {"alpha1": float("nan"), "alpha2": float("nan"),
                "scales": scales.tolist(), "fluctuations": fluct.tolist()}

    log_s = np.log(scales)
    log_f = np.log(fluct)

    # Alpha1: short-term (scales 4-16)
    mask1 = scales <= 16
    if np.sum(mask1) >= 2:
        alpha1 = np.polyfit(log_s[mask1], log_f[mask1], 1)[0]
    else:
        alpha1 = float("nan")

    # Alpha2: long-term (scales 16-64)
    mask2 = scales >= 16
    if np.sum(mask2) >= 2:
        alpha2 = np.polyfit(log_s[mask2], log_f[mask2], 1)[0]
    else:
        alpha2 = float("nan")

    return {
        "alpha1": alpha1,
        "alpha2": alpha2,
        "scales": scales.tolist(),
        "fluctuations": fluct.tolist(),
        "log_scales": log_s.tolist(),
        "log_fluctuations": log_f.tolist(),
    }
