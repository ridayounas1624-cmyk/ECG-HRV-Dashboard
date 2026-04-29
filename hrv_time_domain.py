"""
Time-Domain HRV Engine — Phase 3a
Computes: Mean RR, Mean HR, SDNN, RMSSD, NN50, pNN50
"""
import numpy as np


def compute_time_domain(rr_intervals):
    """
    Compute all time-domain HRV metrics from RR intervals (ms).
    Returns dict of metrics.
    """
    rr = np.array(rr_intervals, dtype=float)
    if len(rr) < 2:
        return {"error": "Need at least 2 RR intervals"}

    diff_rr = np.diff(rr)
    nn50_mask = np.abs(diff_rr) > 50

    metrics = {
        "mean_rr": np.mean(rr),
        "std_rr": np.std(rr),
        "mean_hr": 60000.0 / np.mean(rr),
        "std_hr": np.std(60000.0 / rr),
        "min_hr": 60000.0 / np.max(rr),
        "max_hr": 60000.0 / np.min(rr),
        "sdnn": np.std(rr, ddof=1),
        "rmssd": np.sqrt(np.mean(diff_rr ** 2)),
        "nn50": int(np.sum(nn50_mask)),
        "pnn50": float(np.sum(nn50_mask)) / len(diff_rr) * 100,
        "median_rr": np.median(rr),
        "range_rr": np.max(rr) - np.min(rr),
        "n_intervals": len(rr),
    }
    return metrics


def get_tachogram_data(rr_intervals):
    """Return cumulative time axis and RR values for tachogram plot."""
    rr = np.array(rr_intervals, dtype=float)
    time_axis = np.cumsum(rr) / 1000.0  # seconds
    return time_axis, rr


def get_hr_trend(rr_intervals):
    """Return time axis and instantaneous HR for HR trend plot."""
    rr = np.array(rr_intervals, dtype=float)
    time_axis = np.cumsum(rr) / 1000.0
    hr = 60000.0 / rr
    return time_axis, hr
