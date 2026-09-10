import os
import io
from pathlib import Path
import pytest
import cv2
import numpy as np
from fastapi.testclient import TestClient

from app.config import DEMO_SAMPLES_DIR
from app.main import app
from app.database import SessionLocal, Base, engine
from app.models import TestRecord
from app.pipeline.marker_detection import detect_aruco_markers
from app.pipeline.homography import compute_homography_and_warp
from app.pipeline.color_correction import apply_color_correction, sample_vial_color
from app.pipeline.classification import classify_reaction, rgb_to_cielab
from scripts.generate_synthetic_samples import generate_all_synthetic_samples

@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    Base.metadata.create_all(bind=engine)
    # Ensure synthetic samples exist
    if not (DEMO_SAMPLES_DIR / "sample_positive_opioid.png").exists():
        generate_all_synthetic_samples()
    yield

def test_marker_detection_and_homography_warp():
    sample_path = DEMO_SAMPLES_DIR / "sample_positive_opioid.png"
    img_bgr = cv2.imread(str(sample_path))
    assert img_bgr is not None

    centers = detect_aruco_markers(img_bgr)
    assert set(centers.keys()) == {0, 1, 2, 3}

    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    warped_rgb, H = compute_homography_and_warp(img_rgb, centers)
    assert warped_rgb.shape == (500, 800, 3)
    assert H.shape == (3, 3)

def test_missing_marker_raises_error():
    sample_path = DEMO_SAMPLES_DIR / "sample_positive_opioid.png"
    img_bgr = cv2.imread(str(sample_path)).copy()
    # Black out top-left corner where marker 0 is
    img_bgr[0:200, 0:200] = 0

    with pytest.raises(ValueError) as excinfo:
        detect_aruco_markers(img_bgr)
    assert "Missing required ArUco marker" in str(excinfo.value) or "No ArUco markers" in str(excinfo.value)

def test_synthetic_samples_classification():
    test_cases = [
        ("sample_positive_opioid.png", "positive_opioid"),
        ("sample_positive_amphetamine.png", "positive_amphetamine"),
        ("sample_negative.png", "negative")
    ]

    for filename, expected_class in test_cases:
        sample_path = DEMO_SAMPLES_DIR / filename
        img_bgr = cv2.imread(str(sample_path))
        centers = detect_aruco_markers(img_bgr)
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        warped_rgb, _ = compute_homography_and_warp(img_rgb, centers)
        corrected_rgb, _ = apply_color_correction(warped_rgb)
        vial_rgb = sample_vial_color(corrected_rgb)

        result = classify_reaction(vial_rgb)
        assert result["classification"] == expected_class, f"Failed for {filename}: got {result['classification']}"
        assert result["confidence_tier"] == "confident"

        # Winner delta_e should be strictly less than 5.0
        if expected_class == "positive_opioid":
            assert result["delta_e_opioid"] < 5.0
        elif expected_class == "positive_amphetamine":
            assert result["delta_e_amphetamine"] < 5.0
        elif expected_class == "negative":
            assert result["delta_e_negative"] < 5.0

def test_inconclusive_classification_edge_case():
    # Borderline color shifted from reference with ΔE between 5.0 and 15.0
    borderline_rgb = np.array([147.2, 62.1, 156.4])
    result = classify_reaction(borderline_rgb)
    assert 5.0 <= result["min_delta_e"] < 15.0
    assert result["classification"] == "inconclusive"
    assert result["confidence_tier"] == "inconclusive"

    # Outlier color with ΔE >= 15.0 defaults to negative per Section 6 Step 8
    outlier_rgb = np.array([0.0, 255.0, 0.0])
    outlier_result = classify_reaction(outlier_rgb)
    assert outlier_result["min_delta_e"] >= 15.0
    assert outlier_result["classification"] == "negative"
    assert outlier_result["confidence_tier"] == "default_negative"

def test_rotation_invariance():
    # Test that 180-degree card rotation correctly normalizes via ArUco marker IDs
    sample_path = DEMO_SAMPLES_DIR / "sample_positive_opioid.png"
    img_bgr = cv2.imread(str(sample_path))
    rotated_180 = cv2.rotate(img_bgr, cv2.ROTATE_180)

    centers = detect_aruco_markers(rotated_180)
    assert set(centers.keys()) == {0, 1, 2, 3}

    img_rgb = cv2.cvtColor(rotated_180, cv2.COLOR_BGR2RGB)
    warped_rgb, _ = compute_homography_and_warp(img_rgb, centers)
    corrected_rgb, _ = apply_color_correction(warped_rgb)
    vial_rgb = sample_vial_color(corrected_rgb)
    result = classify_reaction(vial_rgb)
    assert result["classification"] == "positive_opioid"
    assert result["delta_e_opioid"] < 5.0

def test_reference_card_endpoints():
    client = TestClient(app)
    resp_png = client.get("/api/reference-card/png")
    assert resp_png.status_code == 200
    assert resp_png.headers["content-type"] == "image/png"
    assert len(resp_png.content) > 1000

    resp_pdf = client.get("/api/reference-card/pdf")
    assert resp_pdf.status_code == 200
    assert resp_pdf.headers["content-type"] == "application/pdf"
    assert len(resp_pdf.content) > 1000

def test_list_tests_date_and_operator_filtering():
    client = TestClient(app)
    # Filter by operator
    resp = client.get("/api/tests?operator_id=OFFICER-4192")
    assert resp.status_code == 200
    data = resp.json()
    for rec in data["records"]:
        assert "4192" in rec["operator_id"]

    # Filter by date range (future date returns 0 records)
    future_resp = client.get("/api/tests?start_date=2099-01-01")
    assert future_resp.status_code == 200
    assert future_resp.json()["total"] == 0

def test_end_to_end_api_flow():
    client = TestClient(app)
    sample_path = DEMO_SAMPLES_DIR / "sample_positive_opioid.png"

    with open(sample_path, "rb") as f:
        file_bytes = f.read()

    # 1. Post test record
    response = client.post(
        "/api/tests",
        data={
            "operator_id": "TEST-OFFICER-007",
            "latitude": "28.6139",
            "longitude": "77.2090"
        },
        files={
            "image": ("sample.png", file_bytes, "image/png")
        }
    )
    assert response.status_code == 201
    data = response.json()
    record_id = data["id"]
    assert data["classification"] == "positive_opioid"
    assert data["operator_id"] == "TEST-OFFICER-007"
    assert data["delta_e_opioid"] < 5.0
    assert len(data["image_hash"]) == 64
    assert len(data["signature"]) == 128

    # 2. Verify signature endpoint
    verify_resp = client.get(f"/api/tests/{record_id}/verify")
    assert verify_resp.status_code == 200
    verify_data = verify_resp.json()
    assert verify_data["valid"] is True
    assert verify_data["signature_valid"] is True
    assert verify_data["image_hash_matches"] is True

    # 3. Test tampering detection
    db = SessionLocal()
    try:
        rec = db.query(TestRecord).filter(TestRecord.id == record_id).first()
        # Tamper operator ID directly in database
        rec.operator_id = "MALICIOUS-TAMPERER"
        db.commit()

        tampered_verify = client.get(f"/api/tests/{record_id}/verify")
        assert tampered_verify.status_code == 200
        tampered_data = tampered_verify.json()
        assert tampered_data["valid"] is False
        assert "mismatch" in tampered_data["message"].lower() or "failed" in tampered_data["message"].lower()
    finally:
        db.close()
