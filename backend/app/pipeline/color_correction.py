from typing import Tuple, Dict, Any
import numpy as np
from app.pipeline.homography import (
    WHITE_PATCH_ROI,
    BLACK_PATCH_ROI,
    VIAL_ROI,
    CANONICAL_WIDTH,
    CANONICAL_HEIGHT,
)

def extract_patch_median(image_rgb: np.ndarray, roi: Dict[str, Any]) -> np.ndarray:
    """
    Extracts the median RGB values from a rectangular region of interest.
    """
    patch = image_rgb[roi["y_min"]:roi["y_max"], roi["x_min"]:roi["x_max"]]
    if patch.size == 0:
        raise ValueError(f"Empty patch sampled for ROI: {roi}")
    return np.median(patch.reshape(-1, 3), axis=0)

def apply_color_correction(
    warped_rgb: np.ndarray
) -> Tuple[np.ndarray, Dict[str, Any]]:
    """
    Samples the white and black reference patches on the canonical card,
    calculates per-channel linear calibration, and applies it to the image.
    Returns:
        corrected_rgb: np.ndarray with same shape, float32 or uint8 clipped to [0, 255]
        calibration_meta: Dict containing observed/expected patch values and gains
    """
    obs_white = extract_patch_median(warped_rgb, WHITE_PATCH_ROI)
    obs_black = extract_patch_median(warped_rgb, BLACK_PATCH_ROI)

    exp_white = WHITE_PATCH_ROI["expected_rgb"]
    exp_black = BLACK_PATCH_ROI["expected_rgb"]

    # Linear correction: (val - black_obs) * (white_exp - black_exp) / (white_obs - black_obs) + black_exp
    range_obs = np.maximum(obs_white - obs_black, 1.0)
    range_exp = exp_white - exp_black
    gain = range_exp / range_obs

    corrected_float = (warped_rgb.astype(np.float32) - obs_black) * gain + exp_black
    corrected_rgb = np.clip(corrected_float, 0.0, 255.0).astype(np.uint8)

    meta = {
        "observed_white": obs_white.tolist(),
        "observed_black": obs_black.tolist(),
        "expected_white": exp_white.tolist(),
        "expected_black": exp_black.tolist(),
        "gains": gain.tolist()
    }
    return corrected_rgb, meta

def sample_vial_color(image_rgb: np.ndarray) -> np.ndarray:
    """
    Samples the median RGB of a fixed circular region-of-interest at the known
    canonical vial location.
    Using median rather than mean provides robustness against specular highlights.
    Returns:
        vial_median_rgb: np.ndarray shape (3,), values in [0, 255]
    """
    h, w, _ = image_rgb.shape
    cx = VIAL_ROI["center_x"]
    cy = VIAL_ROI["center_y"]
    radius = VIAL_ROI["radius"]

    y_indices, x_indices = np.ogrid[:h, :w]
    dist_sq = (x_indices - cx) ** 2 + (y_indices - cy) ** 2
    circle_mask = dist_sq <= (radius ** 2)

    vial_pixels = image_rgb[circle_mask]
    if vial_pixels.size == 0:
        raise ValueError("No pixels found in vial region of interest.")

    median_rgb = np.median(vial_pixels, axis=0)
    return median_rgb
