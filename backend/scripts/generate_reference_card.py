import os
import sys
from pathlib import Path

# Ensure backend root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas

from app.config import ASSETS_DIR
from app.pipeline.homography import (
    CANONICAL_WIDTH,
    CANONICAL_HEIGHT,
    CANONICAL_MARKER_CENTERS,
    WHITE_PATCH_ROI,
    BLACK_PATCH_ROI,
    VIAL_ROI
)

def draw_aruco_marker(aruco_dict, marker_id: int, size: int = 80) -> np.ndarray:
    """Generates an ArUco marker image using modern OpenCV cv2.aruco API."""
    marker_img = cv2.aruco.generateImageMarker(aruco_dict, marker_id, size)
    # Convert grayscale to RGB
    marker_rgb = cv2.cvtColor(marker_img, cv2.COLOR_GRAY2RGB)
    return marker_rgb

def create_reference_card_image(width: int = 800, height: int = 500) -> Image.Image:
    """
    Renders the reference card at canonical resolution (800x500).
    Has ArUco markers 0, 1, 2, 3 at canonical centers, white/black calibration patches,
    and a distinct vial placement ring.
    """
    card = Image.new("RGB", (width, height), color=(252, 252, 253))
    draw = ImageDraw.Draw(card)

    # 1. Subtle card border
    draw.rectangle([10, 10, width - 10, height - 10], outline=(200, 205, 215), width=2)
    draw.rectangle([14, 14, width - 14, height - 14], outline=(230, 235, 240), width=1)

    # 2. Header text
    draw.text((width // 2, 28), "PRISM FIELD TEST REFERENCE CARD", fill=(30, 41, 59), anchor="mm")
    draw.text((width // 2, 44), "Marquis Reagent Presumptive Sealing Module | DICT_4X4_50", fill=(100, 116, 139), anchor="mm")

    # 3. ArUco markers
    aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    marker_size = 70
    half_size = marker_size // 2

    for marker_id, (cx, cy) in CANONICAL_MARKER_CENTERS.items():
        marker_np = draw_aruco_marker(aruco_dict, marker_id, size=marker_size)
        marker_pil = Image.fromarray(marker_np)
        tl_x = int(cx - half_size)
        tl_y = int(cy - half_size)
        card.paste(marker_pil, (tl_x, tl_y))

        # Add small ID label below/above
        label_y = tl_y + marker_size + 8 if cy < height / 2 else tl_y - 12
        draw.text((cx, label_y), f"ID {marker_id}", fill=(71, 85, 105), anchor="mm")

    # 4. White & Black Calibration Patches
    # White patch
    w_roi = WHITE_PATCH_ROI
    draw.rectangle(
        [w_roi["x_min"], w_roi["y_min"], w_roi["x_max"], w_roi["y_max"]],
        fill=tuple(w_roi["expected_rgb"].astype(int)),
        outline=(180, 185, 195),
        width=1
    )
    draw.text(((w_roi["x_min"] + w_roi["x_max"]) // 2, w_roi["y_max"] + 10), "WHITE REF", fill=(100, 116, 139), anchor="mm")

    # Black patch
    b_roi = BLACK_PATCH_ROI
    draw.rectangle(
        [b_roi["x_min"], b_roi["y_min"], b_roi["x_max"], b_roi["y_max"]],
        fill=tuple(b_roi["expected_rgb"].astype(int)),
        outline=(180, 185, 195),
        width=1
    )
    draw.text(((b_roi["x_min"] + b_roi["x_max"]) // 2, b_roi["y_max"] + 10), "BLACK REF", fill=(100, 116, 139), anchor="mm")

    # 5. Vial Placement Target Zone
    vx = VIAL_ROI["center_x"]
    vy = VIAL_ROI["center_y"]
    vr = VIAL_ROI["radius"]

    # Target concentric rings
    draw.ellipse([vx - vr - 8, vy - vr - 8, vx + vr + 8, vy + vr + 8], outline=(148, 163, 184), width=1)
    draw.ellipse([vx - vr, vy - vr, vx + vr, vy + vr], outline=(37, 99, 235), width=3)
    draw.ellipse([vx - 6, vy - 6, vx + 6, vy + 6], outline=(37, 99, 235), width=2)

    # Target Crosshairs
    draw.line([vx - vr - 16, vy, vx - vr + 6, vy], fill=(37, 99, 235), width=2)
    draw.line([vx + vr - 6, vy, vx + vr + 16, vy], fill=(37, 99, 235), width=2)
    draw.line([vx, vy - vr - 16, vx, vy - vr + 6], fill=(37, 99, 235), width=2)
    draw.line([vx, vy + vr - 6, vx, vy + vr + 16], fill=(37, 99, 235), width=2)

    draw.text((vx, vy + vr + 22), "PLACE REACTION VIAL HERE", fill=(30, 41, 59), anchor="mm")
    draw.text((vx, vy + vr + 36), "Center vial over crosshairs before capturing", fill=(100, 116, 139), anchor="mm")

    # 6. Bottom footer
    draw.text((width // 2, height - 25), "TAMPER-EVIDENT FORENSIC CRYPTOGRAPHIC SEALING PROTOCOL", fill=(148, 163, 184), anchor="mm")

    return card

def generate_reference_card_files():
    png_path = ASSETS_DIR / "reference_card.png"
    pdf_path = ASSETS_DIR / "reference_card.pdf"

    # Generate 1600x1000 high-res version for crisp print, and canonical 800x500
    canonical_card = create_reference_card_image(CANONICAL_WIDTH, CANONICAL_HEIGHT)
    canonical_card.save(png_path, "PNG", dpi=(300, 300))
    print(f"Saved printable reference card PNG to: {png_path}")

    # Generate PDF (Landscape A4)
    page_w, page_h = landscape(A4)
    c = canvas.Canvas(str(pdf_path), pagesize=landscape(A4))

    # Calculate dimensions to center the 800x500 card nicely on A4
    margin_x = 40
    avail_w = page_w - (2 * margin_x)
    avail_h = avail_w * (CANONICAL_HEIGHT / CANONICAL_WIDTH)
    margin_y = (page_h - avail_h) / 2

    c.drawImage(str(png_path), margin_x, margin_y, width=avail_w, height=avail_h)
    c.setFont("Helvetica", 9)
    c.setFillColorRGB(0.4, 0.4, 0.4)
    c.drawString(margin_x, margin_y - 20, "PRISM System Card | Print at 100% scale without fit-to-page margins.")
    c.save()
    print(f"Saved printable reference card PDF to: {pdf_path}")

if __name__ == "__main__":
    generate_reference_card_files()
