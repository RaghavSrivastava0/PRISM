#!/usr/bin/env python3
"""
PRISM Offline Calibration Utility
Usage:
    python scripts/calibrate_reference_colors.py --image path/to/reaction_photo.jpg --label positive_opioid
    python scripts/calibrate_reference_colors.py --image path/to/reaction_photo.jpg --label positive_opioid --update
"""

import sys
import json
import argparse
from pathlib import Path
import cv2
import numpy as np

# Ensure backend app is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import REFERENCE_COLORS_PATH
from app.pipeline.marker_detection import detect_aruco_markers
from app.pipeline.homography import compute_homography_and_warp
from app.pipeline.color_correction import apply_color_correction, sample_vial_color
from app.pipeline.classification import rgb_to_cielab

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

def calibrate_image(image_path: str, label: str = None, update_json: bool = False):
    p = Path(image_path)
    if not p.exists():
        print(f"Error: Image file not found: {image_path}", file=sys.stderr)
        sys.exit(1)

    img_bgr = cv2.imread(str(p))
    if img_bgr is None:
        print(f"Error: Failed to read image: {image_path}", file=sys.stderr)
        sys.exit(1)

    print(f"\nProcessing calibration image: {image_path}")
    print(f"Image dimensions: {img_bgr.shape[1]}x{img_bgr.shape[0]}")

    # 1. Detect markers
    try:
        centers = detect_aruco_markers(img_bgr)
        print("[OK] ArUco markers 0, 1, 2, 3 detected successfully.")
    except Exception as e:
        print(f"[ERROR] ArUco marker detection failed: {e}", file=sys.stderr)
        sys.exit(1)

    # 2. Homography and perspective warp
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    warped_rgb, H = compute_homography_and_warp(img_rgb, centers)
    print("[OK] Homography computed and perspective warped to 800x500.")

    # 3. Patch color calibration
    corrected_rgb, meta = apply_color_correction(warped_rgb)
    print(f"[OK] Reference patches sampled:")
    print(f"    Observed White: {meta['observed_white']}")
    print(f"    Observed Black: {meta['observed_black']}")
    print(f"    Gains (R,G,B):  {[round(g, 3) for g in meta['gains']]}")

    # 4. Vial median sampling
    vial_rgb = sample_vial_color(corrected_rgb)
    vial_lab = rgb_to_cielab(vial_rgb)

    lab_formatted = [round(float(x), 2) for x in vial_lab]
    rgb_formatted = [int(round(x)) for x in vial_rgb]

    print("\n" + "="*50)
    print(f"CALIBRATION RESULT FOR: {label or 'Unspecified Reaction'}")
    print("="*50)
    print(f"Median Sampled sRGB: {rgb_formatted}")
    print(f"Calibrated CIELAB:   {lab_formatted}")
    print("="*50)

    if label and label in ["positive_opioid", "positive_amphetamine", "negative"]:
        snippet = f'"{label}": {{\n  "name": "...",\n  "lab": {lab_formatted},\n  "approx_srgb": {rgb_formatted}\n}}'
        print(f"\nJSON snippet for reference_colors.json:\n{snippet}\n")

        if update_json:
            with open(REFERENCE_COLORS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)

            if "profiles" in data and label in data["profiles"]:
                data["profiles"][label]["lab"] = lab_formatted
                data["profiles"][label]["approx_srgb"] = rgb_formatted

                with open(REFERENCE_COLORS_PATH, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)
                print(f"[OK] Updated {REFERENCE_COLORS_PATH} successfully.")
    else:
        print("\nNote: Pass --label [positive_opioid|positive_amphetamine|negative] to generate JSON snippet.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Calibrate PRISM reference colors from physical test photos.")
    parser.add_argument("--image", required=True, help="Path to reaction card photograph")
    parser.add_argument("--label", choices=["positive_opioid", "positive_amphetamine", "negative"],
                        help="Target reaction class label to calibrate")
    parser.add_argument("--update", action="store_true", help="Automatically write calibrated values to reference_colors.json")
    args = parser.parse_args()

    calibrate_image(args.image, args.label, args.update)
