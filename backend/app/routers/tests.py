import os
import uuid
import json
from datetime import datetime, timezone
from typing import Optional, List
from pathlib import Path

import cv2
import numpy as np
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_

from app.config import MEDIA_DIR, DEMO_SAMPLES_DIR, ASSETS_DIR
from app.database import get_db
from app.models import TestRecord
from app.schemas import (
    TestRecordResponse,
    TestRecordListResponse,
    VerificationResponse,
    PublicKeyResponse,
    DemoSampleInfo
)
from app.pipeline.marker_detection import detect_aruco_markers
from app.pipeline.homography import compute_homography_and_warp
from app.pipeline.color_correction import apply_color_correction, sample_vial_color
from app.pipeline.classification import classify_reaction
from app.crypto.hashing import compute_sha256
from app.crypto.signing import (
    create_canonical_payload,
    format_utc_timestamp,
    sign_payload,
    verify_signature,
    get_public_key,
    get_public_key_pem,
    get_public_key_raw_bytes
)

router = APIRouter(prefix="/api", tags=["PRISM Tests"])

@router.get("/public-key", response_model=PublicKeyResponse)
def get_server_public_key():
    """
    Returns the server's Ed25519 public key in PEM and hex formats
    for independent verification of test records.
    """
    pem = get_public_key_pem()
    raw_hex = get_public_key_raw_bytes().hex()
    return PublicKeyResponse(
        public_key_pem=pem,
        public_key_hex=raw_hex,
        algorithm="Ed25519"
    )

@router.get("/reference-card/png")
def get_reference_card_png():
    """
    Serves the printable PRISM reference card PNG (300 DPI).
    """
    png_path = ASSETS_DIR / "reference_card.png"
    if not png_path.exists():
        from scripts.generate_reference_card import generate_reference_card_files
        generate_reference_card_files()
    return FileResponse(path=png_path, media_type="image/png", filename="PRISM_Reference_Card.png")

@router.get("/reference-card/pdf")
def get_reference_card_pdf():
    """
    Serves the printable PRISM reference card PDF (A4 Landscape).
    """
    pdf_path = ASSETS_DIR / "reference_card.pdf"
    if not pdf_path.exists():
        from scripts.generate_reference_card import generate_reference_card_files
        generate_reference_card_files()
    return FileResponse(path=pdf_path, media_type="application/pdf", filename="PRISM_Reference_Card.pdf")

@router.get("/demo-samples", response_model=List[DemoSampleInfo])
def list_demo_samples():
    """
    Lists bundled synthetic demo samples for 1-click execution on the capture screen.
    """
    manifest_path = DEMO_SAMPLES_DIR / "samples_manifest.json"
    if not manifest_path.exists():
        from scripts.generate_synthetic_samples import generate_all_synthetic_samples
        generate_all_synthetic_samples()

    with open(manifest_path, "r", encoding="utf-8") as f:
        samples = json.load(f)
    return samples

@router.get("/demo-samples/{filename}")
def get_demo_sample_file(filename: str):
    """
    Serves a synthetic demo sample image file.
    """
    clean_filename = Path(filename).name
    file_path = DEMO_SAMPLES_DIR / clean_filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Demo sample not found")
    return FileResponse(path=file_path, media_type="image/png")

@router.post("/tests", response_model=TestRecordResponse, status_code=201)
async def create_test_record(
    image: UploadFile = File(...),
    operator_id: str = Form(...),
    latitude: Optional[float] = Form(None),
    longitude: Optional[float] = Form(None),
    db: Session = Depends(get_db)
):
    """
    End-to-End Processing Pipeline:
    1. Save raw image
    2. Detect ArUco markers 0, 1, 2, 3
    3. Warp perspective homography to canonical 800x500 rectangle
    4. Sample reference patches & apply linear color correction
    5. Sample median vial RGB in circular ROI
    6. Convert to CIELAB & classify against Marquis profiles via ΔE00
    7. Hash corrected image with SHA-256
    8. Deterministically serialize canonical payload & sign with Ed25519
    9. Persist record to database
    """
    image_bytes = await image.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty image upload received.")

    # Decode image via OpenCV
    np_arr = np.frombuffer(image_bytes, np.uint8)
    img_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise HTTPException(status_code=400, detail="Invalid image format or unreadable image file.")

    record_id = str(uuid.uuid4())
    img_name = image.filename if image.filename else "image.png"
    raw_ext = Path(img_name).suffix.lower() or ".png"
    raw_filename = f"{record_id}_raw{raw_ext}"
    corrected_filename = f"{record_id}_corrected.png"

    raw_path = MEDIA_DIR / raw_filename
    corrected_path = MEDIA_DIR / corrected_filename

    # Save raw image
    with open(raw_path, "wb") as f:
        f.write(image_bytes)

    # 1. Detect ArUco markers
    try:
        marker_centers = detect_aruco_markers(img_bgr)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=f"Marker detection failed: {str(e)}")

    # 2. Perspective homography & warping
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    try:
        warped_rgb, _ = compute_homography_and_warp(img_rgb, marker_centers)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Homography warping failed: {str(e)}")

    # 3. Patch color calibration
    try:
        corrected_rgb, calib_meta = apply_color_correction(warped_rgb)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Color calibration failed: {str(e)}")

    # 4. Vial circular ROI median sampling
    try:
        vial_rgb = sample_vial_color(corrected_rgb)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Vial sampling failed: {str(e)}")

    # 5. Classification
    classification_res = classify_reaction(vial_rgb)

    # 6. Save corrected canonical image to disk
    corrected_bgr = cv2.cvtColor(corrected_rgb, cv2.COLOR_RGB2BGR)
    cv2.imwrite(str(corrected_path), corrected_bgr)

    # 7. Hash corrected image bytes (SHA-256)
    with open(corrected_path, "rb") as f:
        corrected_bytes = f.read()
    image_hash = compute_sha256(corrected_bytes)

    # 8. Deterministic signing
    now_utc = datetime.now(timezone.utc)
    timestamp_str = format_utc_timestamp(now_utc)

    canonical_payload = create_canonical_payload(
        image_hash=image_hash,
        timestamp=timestamp_str,
        latitude=latitude,
        longitude=longitude,
        operator_id=operator_id.strip(),
        classification=classification_res["classification"]
    )
    signature = sign_payload(canonical_payload)

    # 9. Store in DB
    record = TestRecord(
        id=record_id,
        created_at=now_utc,
        operator_id=operator_id.strip(),
        latitude=latitude,
        longitude=longitude,
        image_path=f"/media/{raw_filename}",
        corrected_image_path=f"/media/{corrected_filename}",
        image_hash=image_hash,
        classification=classification_res["classification"],
        delta_e_opioid=classification_res["delta_e_opioid"],
        delta_e_amphetamine=classification_res["delta_e_amphetamine"],
        delta_e_negative=classification_res["delta_e_negative"],
        canonical_payload=canonical_payload,
        signature=signature
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return record

@router.get("/tests", response_model=TestRecordListResponse)
def list_tests(
    classification: Optional[str] = Query(None),
    operator_id: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None, description="Filter records created on or after this ISO date/timestamp"),
    end_date: Optional[str] = Query(None, description="Filter records created on or before this ISO date/timestamp"),
    search: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """
    Searchable and filterable dashboard records by classification, operator, date range, and text search.
    """
    query = db.query(TestRecord)

    if classification and classification != "all":
        query = query.filter(TestRecord.classification == classification)

    if operator_id:
        query = query.filter(TestRecord.operator_id.ilike(f"%{operator_id}%"))

    if start_date:
        try:
            # Handle YYYY-MM-DD or full ISO format
            if len(start_date) == 10:
                s_dt = datetime.fromisoformat(f"{start_date}T00:00:00+00:00")
            else:
                s_dt = datetime.fromisoformat(start_date.replace("Z", "+00:00"))
            query = query.filter(TestRecord.created_at >= s_dt)
        except Exception:
            pass

    if end_date:
        try:
            if len(end_date) == 10:
                e_dt = datetime.fromisoformat(f"{end_date}T23:59:59.999999+00:00")
            else:
                e_dt = datetime.fromisoformat(end_date.replace("Z", "+00:00"))
            query = query.filter(TestRecord.created_at <= e_dt)
        except Exception:
            pass

    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                TestRecord.id.ilike(search_pattern),
                TestRecord.operator_id.ilike(search_pattern),
                TestRecord.classification.ilike(search_pattern),
                TestRecord.image_hash.ilike(search_pattern)
            )
        )

    total = query.count()
    records = query.order_by(desc(TestRecord.created_at)).offset(skip).limit(limit).all()

    return TestRecordListResponse(records=records, total=total)

@router.get("/tests/{test_id}", response_model=TestRecordResponse)
def get_test_record(test_id: str, db: Session = Depends(get_db)):
    record = db.query(TestRecord).filter(TestRecord.id == test_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Test record not found")
    return record

@router.get("/tests/{test_id}/verify", response_model=VerificationResponse)
def verify_test_record(test_id: str, db: Session = Depends(get_db)):
    """
    Independently verifies the tamper-evident digital seal of a test record:
    1. Recomputes SHA-256 hash of stored corrected image on disk.
    2. Reconstructs canonical JSON payload byte-for-byte.
    3. Verifies Ed25519 digital signature against server's public key.
    """
    record = db.query(TestRecord).filter(TestRecord.id == test_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Test record not found")

    # 1. Check disk image hash
    corrected_file_rel = record.corrected_image_path.replace("/media/", "")
    disk_path = MEDIA_DIR / corrected_file_rel
    image_hash_matches = False

    if disk_path.exists():
        with open(disk_path, "rb") as f:
            disk_bytes = f.read()
        recomputed_image_hash = compute_sha256(disk_bytes)
        image_hash_matches = (recomputed_image_hash.lower() == record.image_hash.lower())

    # 2. Reconstruct canonical payload exactly from record fields
    ts_str = format_utc_timestamp(record.created_at)

    recomputed_payload = create_canonical_payload(
        image_hash=record.image_hash,
        timestamp=ts_str,
        latitude=record.latitude,
        longitude=record.longitude,
        operator_id=record.operator_id,
        classification=record.classification
    )

    # 3. Verify Ed25519 signature
    # Notice: we verify against stored record.canonical_payload to ensure exact match
    payload_matches_stored = (recomputed_payload == record.canonical_payload)
    sig_valid = verify_signature(record.canonical_payload, record.signature)

    overall_valid = bool(sig_valid and payload_matches_stored and image_hash_matches)

    if overall_valid:
        msg = "Cryptographic seal verified: image hash matches disk file and Ed25519 signature is authentic."
    else:
        reasons = []
        if not image_hash_matches:
            reasons.append("Image hash mismatch (image on disk may have been modified or deleted)")
        if not payload_matches_stored:
            reasons.append("Canonical payload mismatch (record metadata was modified)")
        if not sig_valid:
            reasons.append("Invalid Ed25519 signature")
        msg = f"Verification failed: {', '.join(reasons)}"

    return VerificationResponse(
        valid=overall_valid,
        test_id=record.id,
        image_hash_matches=image_hash_matches,
        signature_valid=sig_valid,
        recomputed_payload=recomputed_payload,
        stored_payload=record.canonical_payload,
        message=msg
    )
