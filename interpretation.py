"""
Physiological Translation Layer — Phase 4
Rule-based clinical insight generation from HRV metrics.
"""


def interpret_time_domain(metrics):
    """Generate insights from time-domain HRV metrics."""
    insights = []
    if "error" in metrics:
        return ["Insufficient data for time-domain analysis."]

    rmssd = metrics.get("rmssd", 0)
    sdnn = metrics.get("sdnn", 0)
    mean_hr = metrics.get("mean_hr", 0)
    pnn50 = metrics.get("pnn50", 0)

    # RMSSD interpretation
    if rmssd > 40:
        insights.append(("success", "High RMSSD ({:.1f} ms) indicates strong parasympathetic regulation and healthy vagal tone.".format(rmssd)))
    elif rmssd > 20:
        insights.append(("info", "Moderate RMSSD ({:.1f} ms) suggests normal autonomic function.".format(rmssd)))
    else:
        insights.append(("warning", "Low RMSSD ({:.1f} ms) may indicate reduced vagal tone — potential autonomic dysfunction.".format(rmssd)))

    # SDNN interpretation
    if sdnn > 100:
        insights.append(("success", "High SDNN ({:.1f} ms) reflects robust overall HRV and autonomic resilience.".format(sdnn)))
    elif sdnn > 50:
        insights.append(("info", "Normal SDNN ({:.1f} ms) indicates adequate autonomic variability.".format(sdnn)))
    else:
        insights.append(("warning", "Low SDNN ({:.1f} ms) suggests reduced overall autonomic modulation.".format(sdnn)))

    # HR interpretation
    if mean_hr > 100:
        insights.append(("danger", "Tachycardia detected (HR: {:.0f} bpm) — elevated sympathetic drive.".format(mean_hr)))
    elif mean_hr < 60:
        insights.append(("info", "Bradycardia noted (HR: {:.0f} bpm) — may indicate strong vagal tone or athletic conditioning.".format(mean_hr)))
    else:
        insights.append(("success", "Heart rate ({:.0f} bpm) is within normal resting range.".format(mean_hr)))

    # pNN50
    if pnn50 > 25:
        insights.append(("success", "High pNN50 ({:.1f}%) indicates healthy beat-to-beat variability.".format(pnn50)))
    elif pnn50 < 5:
        insights.append(("warning", "Low pNN50 ({:.1f}%) may suggest reduced parasympathetic modulation.".format(pnn50)))

    return insights


def interpret_frequency_domain(metrics):
    """Generate insights from frequency-domain HRV metrics."""
    insights = []
    if "error" in metrics:
        return ["Insufficient data for frequency-domain analysis."]

    lf_hf = metrics.get("lf_hf_ratio", 1.0)
    lf_norm = metrics.get("lf_norm", 50)
    hf_norm = metrics.get("hf_norm", 50)
    total = metrics.get("total_power", 0)

    # LF/HF ratio — Autonomic See-Saw
    if lf_hf > 2.0:
        insights.append(("danger", "Elevated LF/HF ratio ({:.2f}) suggests sympathetic dominance — possible stress response or hyperarousal state.".format(lf_hf)))
    elif lf_hf > 1.0:
        insights.append(("warning", "Mild sympathetic predominance (LF/HF: {:.2f}) — within physiological range but trending toward stress.".format(lf_hf)))
    elif lf_hf > 0.5:
        insights.append(("success", "Balanced LF/HF ratio ({:.2f}) indicates healthy autonomic equilibrium.".format(lf_hf)))
    else:
        insights.append(("info", "Low LF/HF ratio ({:.2f}) suggests parasympathetic dominance — strong vagal tone and emotional regulation.".format(lf_hf)))

    # Total power
    if total > 0:
        if total < 500:
            insights.append(("warning", "Low total power ({:.0f} ms²) may indicate reduced autonomic modulation capacity.".format(total)))
        elif total > 5000:
            insights.append(("success", "High total power ({:.0f} ms²) reflects strong autonomic regulatory capacity.".format(total)))

    # Normalized powers
    if hf_norm > 60:
        insights.append(("success", "Dominant HF component ({:.1f}% n.u.) — strong vagal/parasympathetic activation.".format(hf_norm)))
    if lf_norm > 70:
        insights.append(("warning", "Dominant LF component ({:.1f}% n.u.) — may reflect sympathetic activation or baroreflex activity.".format(lf_norm)))

    return insights


def interpret_nonlinear(poincare, entropy_result, dfa_result):
    """Generate insights from nonlinear HRV metrics."""
    insights = []

    # Poincaré
    if poincare and "error" not in poincare:
        sd1 = poincare.get("sd1", 0)
        sd2 = poincare.get("sd2", 0)
        ratio = poincare.get("sd1_sd2_ratio", 0)

        if ratio < 0.5:
            insights.append(("warning", "Low SD1/SD2 ratio ({:.3f}) suggests reduced short-term variability relative to long-term — possible autonomic rigidity.".format(ratio)))
        elif ratio > 1.0:
            insights.append(("info", "High SD1/SD2 ratio ({:.3f}) indicates dominant short-term variability.".format(ratio)))
        else:
            insights.append(("success", "Balanced SD1/SD2 ratio ({:.3f}) reflects healthy short/long-term variability balance.".format(ratio)))

    # Sample Entropy
    if entropy_result:
        sampen = entropy_result.get("sample_entropy", float("nan"))
        if not (sampen != sampen):  # not NaN
            if sampen < 1.0:
                insights.append(("warning", "Reduced Sample Entropy ({:.3f}) may indicate decreased autonomic complexity — potential loss of physiological adaptability.".format(sampen)))
            elif sampen > 2.0:
                insights.append(("success", "High Sample Entropy ({:.3f}) reflects complex, healthy autonomic dynamics.".format(sampen)))
            else:
                insights.append(("info", "Normal Sample Entropy ({:.3f}) indicates adequate system complexity.".format(sampen)))

    # DFA
    if dfa_result:
        a1 = dfa_result.get("alpha1", float("nan"))
        a2 = dfa_result.get("alpha2", float("nan"))

        if not (a1 != a1):  # not NaN
            if 0.85 <= a1 <= 1.15:
                insights.append(("success", "DFA α₁ = {:.3f} — healthy fractal scaling with 1/f-like dynamics.".format(a1)))
            elif a1 > 1.5:
                insights.append(("danger", "DFA α₁ = {:.3f} — loss of fractal complexity, possible pathological state.".format(a1)))
            elif a1 < 0.65:
                insights.append(("warning", "DFA α₁ = {:.3f} — anti-correlated dynamics, unusual pattern.".format(a1)))

    return insights


def get_autonomic_state(lf_hf_ratio):
    """Classify autonomic state from LF/HF ratio."""
    if lf_hf_ratio > 3.0:
        return "High Sympathetic Activation", "danger"
    elif lf_hf_ratio > 2.0:
        return "Sympathetic Dominance", "warning"
    elif lf_hf_ratio > 1.0:
        return "Mild Sympathetic Shift", "info"
    elif lf_hf_ratio > 0.5:
        return "Autonomic Balance", "success"
    else:
        return "Parasympathetic Dominance", "success"
