import os
import sys
import json
from pathlib import Path

# Ensure backend root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cv2
import numpy as np
from PIL import Image, ImageDraw

from app.config import DEMO_SAMPLES_DIR, REFERENCE_COLORS_PATH
from app.pipeline.homography import (
    CANONICAL_WIDTH,
    CANONICAL_HEIGHT,
    CANONICAL_MARKER_CENTERS,
    WHITE_PATCH_ROI,
    BLACK_PATCH_ROI,
    VIAL_ROI
)
from scripts.generate_reference_card import create_reference_card_image

DEMO_SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

SAMPLES_CONFIG = [
    {
        "id": "sample_opioid",
        "name": "Demo Sample: Positive – Opioid",
        "expected_classification": "positive_opioid",
        "filename": "sample_positive_opioid.png",
        "description": "Marquis reagent turning deep purple upon contact with opioid compounds.",
        "vial_rgb": [120, 35, 130]  # Purple
    },
    {
        "id": "sample_amphetamine",
        "name": "Demo Sample: Positive – Amphetamine",
        "expected_classification": "positive_amphetamine",
        "filename": "sample_positive_amphetamine.png",
        "description": "Marquis reagent turning orange/brown upon contact with amphetamine compounds.",
        "vial_rgb": [190, 85, 20]   # Orange/Brown
    },
    {
        "id": "sample_negative",
        "name": "Demo Sample: Negative (Unreacted)",
        "expected_classification": "negative",
        "filename": "sample_negative.png",
        "description": "Marquis reagent showing baseline unreacted pale yellow color (negative test).",
        "vial_rgb": [245, 240, 215]  # Pale unreacted
    },
    {
        "id": "sample_inconclusive",
        "name": "Demo Sample: Inconclusive Reaction",
        "expected_classification": "inconclusive",
        "filename": "sample_inconclusive.png",
        "description": "Ambiguous reaction color falling between thresholds (5.0 <= ΔE00 < 15.0).",
        "vial_rgb": [147, 62, 156]   # Mid-shift purple/magenta
    }
]

def generate_synthetic_image(sample_meta: dict, add_perspective_tilt: bool = True) -> Image.Image:
    """
    Renders the reference card with the simulated vial reaction,
    placed on a realistic surface with slight perspective transform
    so homography and ArUco detection are properly exercised.
    """
    # 1. Base reference card
    card = create_reference_card_image(CANONICAL_WIDTH, CANONICAL_HEIGHT)
    draw = ImageDraw.Draw(card)

    # 2. Fill the vial zone with the simulated reagent color
    vx = VIAL_ROI["center_x"]
    vy = VIAL_ROI["center_y"]
    vr = VIAL_ROI["radius"] - 4

    rgb = tuple(sample_meta["vial_rgb"])
    # Draw realistic vial meniscus / gradient
    draw.ellipse([vx - vr, vy - vr, vx + vr, vy + vr], fill=rgb, outline=(40, 40, 40), width=2)
    # Highlight to simulate glass vial reflection (slightly off-center)
    highlight_color = tuple(min(255, c + 40) for c in rgb)
    draw.ellipse([vx - 14, vy - 18, vx - 4, vy - 10], fill=highlight_color)

    # Convert card to OpenCV numpy array
    card_np = np.array(card)

    # 3. Create a larger canvas (representing field tabletop / bench)
    canvas_w, canvas_h = 1000, 700
    canvas_bg = np.full((canvas_h, canvas_w, 3), (228, 231, 235), dtype=np.uint8)

    # Add subtle grid / mat texture to background
    for y in range(0, canvas_h, 40):
        cv2.line(canvas_bg, (0, y), (canvas_w, y), (218, 222, 228), 1)
    for x in range(0, canvas_w, 40):
        cv2.line(canvas_bg, (x, 0), (x, canvas_h), (218, 222, 228), 1)

    if add_perspective_tilt:
        # Realistic slight camera angle
        # Source corners on card
        src = np.array([
            [0, 0],
            [CANONICAL_WIDTH, 0],
            [CANONICAL_WIDTH, CANONICAL_HEIGHT],
            [0, CANONICAL_HEIGHT]
        ], dtype=np.float32)

        # Destination quad on table canvas (slight perspective slant)
        dst = np.array([
            [105.0, 95.0],   # top-left
            [885.0, 110.0],  # top-right
            [895.0, 590.0],  # bottom-right
            [95.0, 580.0]    # bottom-left
        ], dtype=np.float32)

        M = cv2.getPerspectiveTransform(src, dst)
        warped_card = cv2.warpPerspective(
            card_np, M, (canvas_w, canvas_h),
            borderMode=cv2.BORDER_TRANSPARENT
        )

        # Blend onto canvas
        mask = cv2.warpPerspective(
            np.ones((CANONICAL_HEIGHT, CANONICAL_WIDTH), dtype=np.uint8) * 255,
            M, (canvas_w, canvas_h)
        )
        mask_3ch = cv2.merge([mask, mask, mask])
        final_img = np.where(mask_3ch > 0, warped_card, canvas_bg)
    else:
        # Center card directly
        ox = (canvas_w - CANONICAL_WIDTH) // 2
        oy = (canvas_h - CANONICAL_HEIGHT) // 2
        canvas_bg[oy:oy + CANONICAL_HEIGHT, ox:ox + CANONICAL_WIDTH] = card_np
        final_img = canvas_bg

    return Image.fromarray(final_img)

def generate_all_synthetic_samples():
    metadata = []
    for sample in SAMPLES_CONFIG:
        img = generate_synthetic_image(sample, add_perspective_tilt=True)
        out_path = DEMO_SAMPLES_DIR / sample["filename"]
        img.save(out_path, "PNG")
        print(f"Generated synthetic sample: {out_path}")
        metadata.append({
            "id": sample["id"],
            "name": sample["name"],
            "expected_classification": sample["expected_classification"],
            "filename": sample["filename"],
            "description": sample["description"]
        })

    # Save manifest
    manifest_path = DEMO_SAMPLES_DIR / "samples_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"Generated demo samples manifest: {manifest_path}")

if __name__ == "__main__":
    generate_all_synthetic_samples()
