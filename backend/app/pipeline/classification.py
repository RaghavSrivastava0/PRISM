import json
import warnings
from typing import Dict, Any, Tuple
import numpy as np

# Filter out verbose warnings from colour-science regarding optional scipy/matplotlib
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    import colour

from app.config import REFERENCE_COLORS_PATH

def load_reference_profiles() -> Dict[str, Any]:
    with open(REFERENCE_COLORS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("profiles", {})

def rgb_to_cielab(rgb_255: np.ndarray) -> np.ndarray:
    """
    Converts RGB [0..255] to CIELAB using standard sRGB to XYZ to Lab pipeline.
    """
    rgb_normalized = np.clip(rgb_255.astype(np.float64) / 255.0, 0.0, 1.0)
    xyz = colour.sRGB_to_XYZ(rgb_normalized)
    lab = colour.XYZ_to_Lab(xyz)
    return lab

def classify_reaction(
    vial_rgb: np.ndarray,
    reference_profiles: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Computes ΔE2000 between vial LAB and each of the three reference classes:
    - positive_opioid
    - positive_amphetamine
    - negative

    Decision rule:
    d_min, best_class = min over the three
    if d_min < 5: classification = best_class
    elif d_min < 15: classification = "inconclusive"
    else: classification = "negative" (nothing matched confidently -> default to no-reaction)
    """
    if reference_profiles is None:
        reference_profiles = load_reference_profiles()

    vial_lab = rgb_to_cielab(vial_rgb)

    ref_opioid = np.array(reference_profiles["positive_opioid"]["lab"], dtype=np.float64)
    ref_amphetamine = np.array(reference_profiles["positive_amphetamine"]["lab"], dtype=np.float64)
    ref_negative = np.array(reference_profiles["negative"]["lab"], dtype=np.float64)

    d_opioid = float(colour.delta_E(vial_lab, ref_opioid, method="CIE 2000"))
    d_amphetamine = float(colour.delta_E(vial_lab, ref_amphetamine, method="CIE 2000"))
    d_negative = float(colour.delta_E(vial_lab, ref_negative, method="CIE 2000"))

    candidates = [
        (d_opioid, "positive_opioid"),
        (d_amphetamine, "positive_amphetamine"),
        (d_negative, "negative"),
    ]

    candidates.sort(key=lambda x: x[0])
    d_min, best_class = candidates[0]

    if d_min < 5.0:
        classification = best_class
        confidence_tier = "confident"
    elif d_min < 15.0:
        classification = "inconclusive"
        confidence_tier = "inconclusive"
    else:
        classification = "negative"
        confidence_tier = "default_negative"

    return {
        "classification": classification,
        "confidence_tier": confidence_tier,
        "delta_e_opioid": round(d_opioid, 2),
        "delta_e_amphetamine": round(d_amphetamine, 2),
        "delta_e_negative": round(d_negative, 2),
        "min_delta_e": round(d_min, 2),
        "best_matching_class": best_class,
        "vial_lab": [round(float(x), 2) for x in vial_lab],
        "vial_rgb": [round(float(x), 1) for x in vial_rgb]
    }
