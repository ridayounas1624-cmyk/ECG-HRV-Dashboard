"""
Synthetic ECG Generator & Validation Lab — Phase 6
Generates synthetic ECG using NeuroKit2 with configurable noise injection.
"""
import numpy as np


def generate_synthetic_ecg(duration=30, fs=500, heart_rate=72, noise_level=0.05,
                           baseline_drift=0.1, powerline_noise=0.0,
                           motion_artifact=0.0, arrhythmia=False):
    """
    Generate synthetic ECG signal.
    Uses NeuroKit2 ecg_simulate if available, else manual Gaussian kernel method.
    """
    try:
        import neurokit2 as nk
        ecg_clean = nk.ecg_simulate(
            duration=duration,
            sampling_rate=fs,
            heart_rate=heart_rate,
            noise=0,
            method="ecgsyn"
        )
        ecg_clean = np.array(ecg_clean)
    except Exception:
        ecg_clean = _manual_ecg_generate(duration, fs, heart_rate)

    # Inject noise
    ecg_noisy = ecg_clean.copy()

    # Gaussian noise
    if noise_level > 0:
        ecg_noisy += noise_level * np.random.randn(len(ecg_noisy))

    # Baseline wander (sinusoidal drift)
    if baseline_drift > 0:
        t = np.arange(len(ecg_noisy)) / fs
        ecg_noisy += baseline_drift * np.sin(2 * np.pi * 0.15 * t)
        ecg_noisy += baseline_drift * 0.5 * np.sin(2 * np.pi * 0.05 * t)

    # Powerline noise (50/60 Hz)
    if powerline_noise > 0:
        t = np.arange(len(ecg_noisy)) / fs
        ecg_noisy += powerline_noise * np.sin(2 * np.pi * 50 * t)

    # Motion artifacts (random impulses)
    if motion_artifact > 0:
        n_artifacts = int(motion_artifact * 10)
        for _ in range(n_artifacts):
            pos = np.random.randint(0, len(ecg_noisy) - fs)
            width = np.random.randint(fs // 10, fs // 2)
            ecg_noisy[pos:pos+width] += motion_artifact * np.random.randn(width) * 2

    # Simple arrhythmia (PVC simulation)
    if arrhythmia:
        ecg_noisy = _inject_pvc(ecg_noisy, fs, heart_rate)

    return {
        "clean": ecg_clean,
        "noisy": ecg_noisy,
        "fs": fs,
        "duration": duration,
        "heart_rate": heart_rate,
        "params": {
            "noise_level": noise_level,
            "baseline_drift": baseline_drift,
            "powerline_noise": powerline_noise,
            "motion_artifact": motion_artifact,
            "arrhythmia": arrhythmia,
        }
    }


def _manual_ecg_generate(duration, fs, heart_rate):
    """Fallback ECG generator using Gaussian kernels for PQRST complex."""
    t = np.arange(0, duration, 1.0 / fs)
    ecg = np.zeros_like(t)
    beat_interval = 60.0 / heart_rate
    beat_times = np.arange(0, duration, beat_interval)

    for bt in beat_times:
        # P wave
        ecg += 0.15 * np.exp(-((t - bt + 0.16) ** 2) / (2 * 0.01 ** 2))
        # Q wave
        ecg -= 0.1 * np.exp(-((t - bt + 0.04) ** 2) / (2 * 0.005 ** 2))
        # R wave
        ecg += 1.0 * np.exp(-((t - bt) ** 2) / (2 * 0.005 ** 2))
        # S wave
        ecg -= 0.2 * np.exp(-((t - bt - 0.04) ** 2) / (2 * 0.005 ** 2))
        # T wave
        ecg += 0.3 * np.exp(-((t - bt - 0.2) ** 2) / (2 * 0.02 ** 2))

    return ecg


def _inject_pvc(ecg, fs, heart_rate):
    """Inject premature ventricular contractions."""
    beat_samples = int(60.0 / heart_rate * fs)
    n_pvcs = max(1, len(ecg) // (beat_samples * 8))
    ecg_pvc = ecg.copy()
    for _ in range(n_pvcs):
        pos = np.random.randint(beat_samples, len(ecg) - beat_samples)
        width = int(0.08 * fs)
        t_local = np.arange(width) / fs
        pvc = -1.5 * np.exp(-((t_local - 0.04) ** 2) / (2 * 0.01 ** 2))
        pvc += 0.8 * np.exp(-((t_local - 0.06) ** 2) / (2 * 0.015 ** 2))
        end = min(pos + width, len(ecg_pvc))
        ecg_pvc[pos:end] += pvc[:end-pos]
    return ecg_pvc
