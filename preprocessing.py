"""
ECG Preprocessing Pipeline — Phase 1
"""
import numpy as np
from scipy.signal import butter, filtfilt, iirnotch

try:
    import pywt
    HAS_PYWT = True
except ImportError:
    HAS_PYWT = False


def remove_baseline_wander(signal, fs, cutoff=0.5, order=2):
    nyq = 0.5 * fs
    b, a = butter(order, cutoff / nyq, btype="high")
    return filtfilt(b, a, signal)


def remove_powerline_noise(signal, fs, freq=50.0, quality=30.0):
    b, a = iirnotch(freq, quality, fs)
    filtered = filtfilt(b, a, signal)
    if 2 * freq < fs / 2:
        b2, a2 = iirnotch(2 * freq, quality, fs)
        filtered = filtfilt(b2, a2, filtered)
    return filtered


def bandpass_filter(signal, fs, lowcut=0.5, highcut=40.0, order=4):
    nyq = 0.5 * fs
    low = max(lowcut / nyq, 1e-5)
    high = min(highcut / nyq, 1.0 - 1e-5)
    b, a = butter(order, [low, high], btype="band")
    return filtfilt(b, a, signal)


def moving_average_smooth(signal, window=5):
    if window < 2:
        return signal.copy()
    kernel = np.ones(window) / window
    return np.convolve(signal, kernel, mode="same")


def wavelet_denoise(signal, wavelet="sym4", level=4):
    if not HAS_PYWT:
        return signal.copy()
    coeffs = pywt.wavedec(signal, wavelet, level=level)
    sigma = np.median(np.abs(coeffs[-1])) / 0.6745
    threshold = sigma * np.sqrt(2 * np.log(len(signal)))
    denoised_coeffs = [coeffs[0]]
    for c in coeffs[1:]:
        denoised_coeffs.append(pywt.threshold(c, threshold, mode="soft"))
    return pywt.waverec(denoised_coeffs, wavelet)[:len(signal)]


def normalize_signal(signal):
    std = np.std(signal)
    if std < 1e-10:
        return signal - np.mean(signal)
    return (signal - np.mean(signal)) / std


def compute_snr(clean, noisy):
    noise = noisy - clean
    p_signal = np.mean(clean ** 2)
    p_noise = np.mean(noise ** 2)
    if p_noise < 1e-20:
        return float("inf")
    return 10 * np.log10(p_signal / p_noise)


def estimate_snr_improvement(raw, filtered):
    noise_power = np.mean((raw - filtered) ** 2)
    filtered_power = np.mean(filtered ** 2)
    if noise_power < 1e-20:
        return float("inf")
    return 10 * np.log10(filtered_power / noise_power)


def full_preprocessing_pipeline(signal, fs, lowcut=0.5, highcut=40.0,
                                 notch_freq=50.0, use_wavelet=True,
                                 wavelet="sym4", wavelet_level=4,
                                 smooth_window=3):
    results = {"raw": signal.copy(), "stages": []}

    baseline_removed = remove_baseline_wander(signal, fs, cutoff=max(lowcut, 0.5))
    results["baseline_removed"] = baseline_removed
    results["stages"].append("Baseline Removed")

    notch_filtered = remove_powerline_noise(baseline_removed, fs, freq=notch_freq)
    results["notch_filtered"] = notch_filtered
    results["stages"].append("Notch Filtered")

    bp_filtered = bandpass_filter(notch_filtered, fs, lowcut=lowcut, highcut=highcut)
    results["bandpass_filtered"] = bp_filtered
    results["stages"].append("Bandpass Filtered")

    current = bp_filtered

    if use_wavelet and HAS_PYWT:
        wt_denoised = wavelet_denoise(current, wavelet=wavelet, level=wavelet_level)
        results["wavelet_denoised"] = wt_denoised
        results["stages"].append("Wavelet Denoised")
        current = wt_denoised

    if smooth_window > 1:
        smoothed = moving_average_smooth(current, window=smooth_window)
        results["smoothed"] = smoothed
        results["stages"].append("Smoothed")
        current = smoothed

    normalized = normalize_signal(current)
    results["normalized"] = normalized
    results["stages"].append("Normalized")

    results["snr_improvement"] = estimate_snr_improvement(signal, current)
    results["final_clean"] = current
    return results
