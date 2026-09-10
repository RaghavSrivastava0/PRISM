import os
import sys
import shutil
import uuid
from datetime import datetime, timezone, timedelta
from pathlib import Path
import cv2

# Ensure backend app is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import MEDIA_DIR, DEMO_SAMPLES_DIR
from app.database import engine, SessionLocal, Base
from app.models import TestRecord
from app.pipeline.marker_detection import detect_aruco_markers
from app.pipeline.homography import compute_homography_and_warp
from app.pipeline.color_correction import apply_color_correction, sample_vial_color
from app.pipeline.classification import classify_reaction
from app.crypto.hashing import compute_sha256
from app.crypto.signing import create_canonical_payload, sign_payload

SEED_RECORDS_CONFIG = [
    {
        "operator_id": "OFFICER-4192",
        "sample_filename": "sample_positive_opioid.png",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "time_offset_minutes": -45
    },
    {
        "operator_id": "OFFICER-8821",
        "sample_filename": "sample_positive_amphetamine.png",
        "latitude": 19.0760,
        "longitude": 72.8777,
        "time_offset_minutes": -25
    },
    {
        "operator_id": "OFFICER-1044",
        "sample_filename": "sample_negative.png",
        "latitude": 12.9716,
        "longitude": 77.5946,
        "time_offset_minutes": -10
    }
]

def seed_demo_data(force: bool = False):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        count = db.query(TestRecord).count()
        if count > 0 and not force:
            print(f"[INFO] Database already contains {count} records. Skipping seeding.")
            return

        print("[INFO] Seeding authentic demo records...")
        MEDIA_DIR.mkdir(parents=True, exist_ok=True)

        for cfg in SEED_RECORDS_CONFIG:
            src_path = DEMO_SAMPLES_DIR / cfg["sample_filename"]
            if not src_path.exists():
                print(f"[WARN] Demo sample not found: {src_path}. Generating samples first...")
                from scripts.generate_synthetic_samples import generate_all_synthetic_samples
                generate_all_synthetic_samples()

            record_id = str(uuid.uuid4())
            raw_filename = f"{record_id}_raw.png"
            corrected_filename = f"{record_id}_corrected.png"

            raw_dest = MEDIA_DIR / raw_filename
            corrected_dest = MEDIA_DIR / corrected_filename

            # Copy raw image to media dir
            shutil.copyfile(src_path, raw_dest)

            # Process image through pipeline
            img_bgr = cv2.imread(str(raw_dest))
            centers = detect_aruco_markers(img_bgr)
            img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
            warped_rgb, _ = compute_homography_and_warp(img_rgb, centers)
            corrected_rgb, _ = apply_color_correction(warped_rgb)
            vial_rgb = sample_vial_color(corrected_rgb)
            classification_result = classify_reaction(vial_rgb)

            # Save corrected image (convert RGB back to BGR for cv2.imwrite)
            corrected_bgr = cv2.cvtColor(corrected_rgb, cv2.COLOR_RGB2BGR)
            cv2.imwrite(str(corrected_dest), corrected_bgr)

            # Read corrected image bytes for SHA-256 hash
            with open(corrected_dest, "rb") as f:
                corrected_bytes = f.read()
            image_hash = compute_sha256(corrected_bytes)

            # Timestamp
            dt = datetime.now(timezone.utc) + timedelta(minutes=cfg["time_offset_minutes"])
            timestamp_str = dt.isoformat()

            # Canonical payload and signature
            canonical_payload = create_canonical_payload(
                image_hash=image_hash,
                timestamp=timestamp_str,
                latitude=cfg["latitude"],
                longitude=cfg["longitude"],
                operator_id=cfg["operator_id"],
                classification=classification_result["classification"]
            )
            signature = sign_payload(canonical_payload)

            record = TestRecord(
                id=record_id,
                created_at=dt,
                operator_id=cfg["operator_id"],
                latitude=cfg["latitude"],
                longitude=cfg["longitude"],
                image_path=f"/media/{raw_filename}",
                corrected_image_path=f"/media/{corrected_filename}",
                image_hash=image_hash,
                classification=classification_result["classification"],
                delta_e_opioid=classification_result["delta_e_opioid"],
                delta_e_amphetamine=classification_result["delta_e_amphetamine"],
                delta_e_negative=classification_result["delta_e_negative"],
                canonical_payload=canonical_payload,
                signature=signature
            )
            db.add(record)
            print(f"[OK] Seeded record {record_id} for {cfg['operator_id']} ({classification_result['classification']})")

        db.commit()
        print("[SUCCESS] Demo database seeded successfully.")
    finally:
        db.close()

if __name__ == "__main__":
    force_flag = "--force" in sys.argv
    seed_demo_data(force=force_flag)
