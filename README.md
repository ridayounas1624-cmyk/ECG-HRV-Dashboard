# ECG + HRV Analysis Platform: Algorithmic Telemetry

## Repository
**Main Repository:** [https://github.com/ridayounas1624-cmyk/ecghrvdashboard.git](https://github.com/ridayounas1624-cmyk/ecghrvdashboard.git)

---

## 1. Abstract
This project presents a professional-grade biomedical signal processing platform for Electrocardiogram (ECG) and Heart Rate Variability (HRV) analysis. Built using Python and Streamlit, the system implements a robust 5-phase engineering pipeline—ranging from raw signal acquisition and adaptive QRS detection to multi-domain HRV analytics and physiological interpretation. The platform is designed to provide high-fidelity autonomic nervous system (ANS) telemetry, offering clinical-grade insights into sympathetic and parasympathetic balance.

## 2. Introduction
Heart Rate Variability (HRV) serves as a critical non-invasive window into the autonomic nervous system. By analyzing the micro-fluctuations in time between successive heartbeats (RR intervals), we can estimate the physiological state of an individual, including stress levels, recovery capacity, and overall cardiovascular health. This platform bridges the gap between raw signal processing and clinical storytelling, providing an interactive telemetry console for researchers and healthcare engineers.

## 3. Objectives
- **Signal Integrity:** Implement a modular preprocessing engine to remove baseline wander, powerline interference, and motion artifacts.
- **Robust Detection:** Deploy a Pan-Tompkins inspired engine for accurate R-peak identification across diverse signal qualities.
- **Multi-Domain Analytics:** Compute HRV metrics across Time, Frequency (Welch PSD), and Nonlinear (Poincaré, Entropy, DFA) domains.
- **Clinical Interpretation:** Translate complex mathematical metrics into physiological insights regarding autonomic balance.
- **Interactive Visualization:** Provide a high-performance dark-mode dashboard with Plotly-based medical telemetry aesthetics.

## 4. System Architecture
The platform follows a strict modular architecture:
1.  **Signal Acquisition & Preprocessing:** Baseline removal, Notch filtering, and Wavelet denoising.
2.  **Detection Engine:** Differentiation, Squaring, Integration, and Adaptive Thresholding (Pan-Tompkins).
3.  **Analytics Engine:** Computation of SDNN, RMSSD, LF/HF ratio, SampEn, and DFA alpha-1.
4.  **Translation Layer:** Rule-based logic for sympathetic vs. parasympathetic interpretation.
5.  **Visualization Layer:** Streamlit-based multi-tab UI for deep-dive signal exploration.

## 5. Mathematical Foundations
### Time Domain
- **RMSSD:** Root mean square of successive differences.
- **SDNN:** Standard deviation of NN intervals.

### Frequency Domain (Welch PSD)
- **LF (0.04-0.15 Hz):** Reflects mixed sympathetic and parasympathetic activity.
- **HF (0.15-0.40 Hz):** Primary indicator of vagal (parasympathetic) tone.
- **LF/HF Ratio:** A metric for autonomic balance (The "See-Saw").

### Nonlinear Domain
- **Poincaré Plot:** SD1 (short-term) and SD2 (long-term) variability.
- **Sample Entropy (SampEn):** Measures the complexity and predictability of the RR series.
- **DFA α₁:** Fractal scaling exponent for short-term correlations.

## 6. Methodology
The pipeline processes ECG data sampled at 500Hz. The Pan-Tompkins algorithm uses a 150ms moving window integration for QRS isolation. Frequency domain analysis utilizes a cubic spline resampling (4Hz) before applying the Welch periodogram for power spectral density estimation.

## 7. Results
The platform generates real-time telemetry including:
- Interactive Tachograms and HR trend plots.
- Shaded PSD spectrum highlighting VLF, LF, and HF bands.
- Autonomic balance "See-Saw" visualization.
- Poincaré scatter plots with fitted ellipses.

## 8. Validation
The system includes a **Validation Console** to benchmark detection accuracy against **NeuroKit2** references. It provides Sensitivity, Precision, and F1-Score metrics, along with Bland-Altman plots to visualize agreement between detected RR intervals.

## 9. Discussion
The platform successfully identifies sympathetic dominance (stress/hyperarousal) vs. parasympathetic activation (recovery/vagal tone). High RMSSD and HF power typically correlate with healthy emotional regulation and cardiovascular resilience, while reduced entropy may indicate autonomic rigidity.

## 10. Conclusion
This engineering platform provides a robust framework for ECG-based physiological monitoring. By strictly adhering to the "Algorithmic Telemetry" pipeline, it transforms raw bio-potential signals into actionable clinical insights.

## 11. References
- Pan, J., & Tompkins, W. J. (1985). A real-time QRS detection algorithm. *IEEE Transactions on Biomedical Engineering*.
- Tarvainen, M. P., et al. (2014). Kubios HRV – Heart rate variability analysis software. *Computer Methods and Programs in Biomedicine*.
- Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology (1996). Heart rate variability.

---
**FOR EDUCATIONAL PURPOSES ONLY — NOT FOR CLINICAL DIAGNOSIS.**
