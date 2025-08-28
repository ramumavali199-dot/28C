from typing import Dict, Any

def apply_noise_filters(signal: Dict[str, Any], sentiment_score: float, macro_score: float, min_conf: float) -> Dict[str, Any]:
    if not signal:
        return {}
    conf = signal["confidence"]
    conf += 0.1 * sentiment_score
    conf += macro_score  # can be +/-
    if conf < min_conf:
        return {}
    signal["confidence"] = round(min(0.99, max(0.0, conf)), 3)
    return signal
