"""
Pan-Tompkins QRS Detection Engine — Phase 2
Differentiation → Squaring → MWI → Adaptive Threshold → Peak Detection → Searchback → RR Extraction
"""
import numpy as np
from scipy.signal import find_peaks


def differentiate(signal, fs):
    """Five-point derivative: y[n] = (1/8T)(-x[n-2] - 2x[n-1] + 2x[n+1] + x[n+2])"""
    T = 1.0 / fs
    diff = np.zeros_like(signal)
    for n in range(2, len(signal) - 2):
        diff[n] = (-signal[n-2] - 2*signal[n-1] + 2*signal[n+1] + signal[n+2]) / (8.0 * T)
    return diff


def squaring(signal):
    """Element-wise squaring to amplify QRS and suppress P/T waves."""
    return signal ** 2


def moving_window_integration(signal, fs, window_sec=0.15):
    """Moving window integration. Window = 150ms."""
    window = max(int(window_sec * fs), 1)
    kernel = np.ones(window) / window
    return np.convolve(signal, kernel, mode="same")


def adaptive_threshold_detect(integrated, fs, min_distance_sec=0.2):
    """
    Adaptive thresholding with searchback.
    Dual threshold: SPKI (signal peak), NPKI (noise peak).
    """
    min_dist = int(min_distance_sec * fs)
    peaks, _ = find_peaks(integrated, distance=min_dist)

    if len(peaks) == 0:
        return np.array([], dtype=int)

    # Initialize thresholds
    spki = np.max(integrated[:int(2 * fs)]) * 0.25
    npki = np.mean(integrated[:int(2 * fs)]) * 0.5
    threshold1 = npki + 0.25 * (spki - npki)
    threshold2 = 0.5 * threshold1

    qrs_peaks = []
    rr_intervals = []

    for i, peak in enumerate(peaks):
        if integrated[peak] > threshold1:
            qrs_peaks.append(peak)
            spki = 0.125 * integrated[peak] + 0.875 * spki
            if len(qrs_peaks) > 1:
                rr_intervals.append(qrs_peaks[-1] - qrs_peaks[-2])
        else:
            npki = 0.125 * integrated[peak] + 0.875 * npki

        threshold1 = npki + 0.25 * (spki - npki)
        threshold2 = 0.5 * threshold1

        # Searchback: if no QRS in 1.66 * mean RR, lower threshold
        if len(rr_intervals) > 2 and len(qrs_peaks) > 0:
            rr_mean = np.mean(rr_intervals[-8:]) if len(rr_intervals) >= 8 else np.mean(rr_intervals)
            if i < len(peaks) - 1:
                gap = peaks[i] - qrs_peaks[-1] if qrs_peaks else 0
                if gap > 1.66 * rr_mean:
                    # Search back between last QRS and current
                    start_idx = qrs_peaks[-1] if qrs_peaks else 0
                    search_region = integrated[start_idx:peaks[i]]
                    sb_peaks, _ = find_peaks(search_region, distance=min_dist)
                    for sp in sb_peaks:
                        abs_pos = start_idx + sp
                        if integrated[abs_pos] > threshold2:
                            if abs_pos not in qrs_peaks:
                                qrs_peaks.append(abs_pos)
                                spki = 0.25 * integrated[abs_pos] + 0.75 * spki
                                break

    qrs_peaks = sorted(set(qrs_peaks))
    return np.array(qrs_peaks, dtype=int)


def correct_peaks_to_raw(signal, detected_peaks, window=None, fs=500):
    """Correct detected peaks to actual R-peak locations in raw ECG."""
    if window is None:
        window = int(0.05 * fs)
    corrected = []
    for p in detected_peaks:
        start = max(0, p - window)
        end = min(len(signal), p + window + 1)
        local_max = start + np.argmax(signal[start:end])
        corrected.append(local_max)
    return np.array(corrected, dtype=int)


def extract_rr_intervals(peaks, fs):
    """Extract RR intervals in milliseconds from R-peak indices."""
    if len(peaks) < 2:
        return np.array([])
    rr = np.diff(peaks) / fs * 1000.0  # ms
    return rr


def pan_tompkins_detector(signal, fs):
    """
    Full Pan-Tompkins pipeline.
    Returns dict with intermediate stages and detected peaks.
    """
    # Stage 1: Differentiation
    diff = differentiate(signal, fs)

    # Stage 2: Squaring
    squared = squaring(diff)

    # Stage 3: Moving Window Integration
    integrated = moving_window_integration(squared, fs)

    # Stage 4+5: Adaptive thresholding + peak detection
    detected = adaptive_threshold_detect(integrated, fs)

    # Stage 6: Correct to raw R-peaks
    r_peaks = correct_peaks_to_raw(signal, detected, fs=fs)

    # Stage 7: RR extraction
    rr_intervals = extract_rr_intervals(r_peaks, fs)

    return {
        "differentiated": diff,
        "squared": squared,
        "integrated": integrated,
        "detected_raw": detected,
        "r_peaks": r_peaks,
        "rr_intervals": rr_intervals,
        "n_peaks": len(r_peaks),
    }


def validate_against_neurokit(signal, fs):
    """Compare Pan-Tompkins results with NeuroKit2."""
    try:
        import neurokit2 as nk
        # Our detection
        our = pan_tompkins_detector(signal, fs)

        # NeuroKit2 detection
        _, info = nk.ecg_peaks(signal, sampling_rate=int(fs))
        nk_peaks = info["ECG_R_Peaks"]

        metrics = compute_detection_metrics(our["r_peaks"], nk_peaks, tolerance=int(0.05 * fs))
        metrics["our_count"] = len(our["r_peaks"])
        metrics["nk_count"] = len(nk_peaks)
        metrics["our_peaks"] = our["r_peaks"]
        metrics["nk_peaks"] = np.array(nk_peaks)
        return metrics
    except ImportError:
        return {"error": "NeuroKit2 not installed"}


def compute_detection_metrics(detected, reference, tolerance=25):
    """Compute Sensitivity, Precision, F1, FPR, Missed."""
    tp = 0
    matched_ref = set()
    for d in detected:
        for i, r in enumerate(reference):
            if abs(int(d) - int(r)) <= tolerance and i not in matched_ref:
                tp += 1
                matched_ref.add(i)
                break

    fp = len(detected) - tp
    fn = len(reference) - tp
    tn = 0  # not applicable for peak detection

    sensitivity = tp / (tp + fn) if (tp + fn) > 0 else 0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    f1 = 2 * sensitivity * precision / (sensitivity + precision) if (sensitivity + precision) > 0 else 0
    fpr = fp / len(detected) if len(detected) > 0 else 0

    return {
        "tp": tp, "fp": fp, "fn": fn,
        "sensitivity": sensitivity * 100,
        "precision": precision * 100,
        "f1_score": f1 * 100,
        "false_positive_rate": fpr * 100,
        "missed_peaks": fn,
    }
