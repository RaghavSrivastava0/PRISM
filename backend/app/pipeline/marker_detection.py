from typing import Dict, Tuple, List, Optional
import cv2
import numpy as np

# Marker IDs per Section 6:
# 0: top-left, 1: top-right, 2: bottom-right, 3: bottom-left
REQUIRED_MARKER_IDS = {0, 1, 2, 3}

def detect_aruco_markers(image: np.ndarray) -> Dict[int, Tuple[float, float]]:
    """
    Detect ArUco markers using modern cv2.aruco.ArucoDetector API.
    Uses DICT_4X4_50.
    Returns a dictionary mapping marker_id -> (center_x, center_y).
    Raises ValueError if any of the required markers {0, 1, 2, 3} are not found.
    """
    if image is None or image.size == 0:
        raise ValueError("Empty or invalid image provided for marker detection.")

    # Convert to grayscale if image is color
    if len(image.shape) == 3 and image.shape[2] == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image

    # Modern OpenCV ArUco API
    aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    parameters = cv2.aruco.DetectorParameters()
    detector = cv2.aruco.ArucoDetector(aruco_dict, parameters)

    corners, ids, rejected = detector.detectMarkers(gray)

    if ids is None or len(ids) == 0:
        raise ValueError("No ArUco markers detected in the image.")

    detected_centers: Dict[int, Tuple[float, float]] = {}
    flattened_ids = ids.flatten()

    for idx, marker_id in enumerate(flattened_ids):
        # corners[idx] shape is (1, 4, 2)
        marker_corners = corners[idx][0]
        # Center of the 4 corners
        center = marker_corners.mean(axis=0)
        detected_centers[int(marker_id)] = (float(center[0]), float(center[1]))

    missing = REQUIRED_MARKER_IDS - set(detected_centers.keys())
    if missing:
        raise ValueError(
            f"Missing required ArUco marker(s): {sorted(list(missing))}. "
            f"Detected markers: {sorted(list(detected_centers.keys()))}"
        )

    return detected_centers
