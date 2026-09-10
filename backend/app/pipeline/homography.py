from typing import Dict, Tuple
import cv2
import numpy as np

# Canonical image resolution
CANONICAL_WIDTH = 800
CANONICAL_HEIGHT = 500

# Fixed canonical coordinates for the centers of ArUco markers 0, 1, 2, 3
CANONICAL_MARKER_CENTERS: Dict[int, Tuple[float, float]] = {
    0: (80.0, 80.0),    # Top-Left
    1: (720.0, 80.0),   # Top-Right
    2: (720.0, 420.0),  # Bottom-Right
    3: (80.0, 420.0),   # Bottom-Left
}

# Fixed canonical layout for reference patches and vial ROI
WHITE_PATCH_ROI = {
    "x_min": 200, "x_max": 250,
    "y_min": 55,  "y_max": 105,
    "expected_rgb": np.array([245.0, 245.0, 245.0])
}

BLACK_PATCH_ROI = {
    "x_min": 290, "x_max": 340,
    "y_min": 55,  "y_max": 105,
    "expected_rgb": np.array([15.0, 15.0, 15.0])
}

VIAL_ROI = {
    "center_x": 400,
    "center_y": 270,
    "radius": 45
}

def compute_homography_and_warp(
    image: np.ndarray,
    detected_centers: Dict[int, Tuple[float, float]],
    target_width: int = CANONICAL_WIDTH,
    target_height: int = CANONICAL_HEIGHT
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Computes perspective homography matrix from detected marker centers (0, 1, 2, 3)
    to canonical rectangle coordinates and warps the image.
    Returns:
        warped_image: np.ndarray (target_height, target_width, 3)
        homography_matrix: np.ndarray (3, 3)
    """
    for marker_id in (0, 1, 2, 3):
        if marker_id not in detected_centers:
            raise ValueError(f"Cannot compute homography: missing marker {marker_id}")

    src_points = np.array([
        detected_centers[0],
        detected_centers[1],
        detected_centers[2],
        detected_centers[3]
    ], dtype=np.float32)

    dst_points = np.array([
        CANONICAL_MARKER_CENTERS[0],
        CANONICAL_MARKER_CENTERS[1],
        CANONICAL_MARKER_CENTERS[2],
        CANONICAL_MARKER_CENTERS[3]
    ], dtype=np.float32)

    H, status = cv2.findHomography(src_points, dst_points)
    if H is None:
        raise ValueError("Failed to compute homography matrix from detected markers.")

    warped = cv2.warpPerspective(image, H, (target_width, target_height))
    return warped, H
