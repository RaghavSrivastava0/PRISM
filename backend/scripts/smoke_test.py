#!/usr/bin/env python3
"""
PRISM Live Stack Smoke Test
Verifies health, swagger docs, frontend proxy, and runs all 3 synthetic samples
through the live API verifying 2xx status, classification, and cryptographic seal verification.
"""

import sys
from pathlib import Path
import httpx

BACKEND_URL = "http://127.0.0.1:8000"
FRONTEND_URL = "http://localhost:5173"
DEMO_SAMPLES_DIR = Path(__file__).resolve().parent.parent / "demo_samples"

def run_smoke_tests():
    print("=" * 60)
    print("PRISM LIVE STACK SMOKE TEST")
    print("=" * 60)

    # 1. Health check
    try:
        r = httpx.get(f"{BACKEND_URL}/api/health", timeout=5.0)
        assert r.status_code == 200, f"Backend health returned {r.status_code}"
        print(f"[OK] Backend health: {r.status_code} {r.json()}")
    except Exception as e:
        print(f"[FAIL] Backend health check failed: {e}")
        sys.exit(1)

    # 2. Swagger docs
    try:
        r = httpx.get(f"{BACKEND_URL}/docs", timeout=5.0)
        assert r.status_code == 200, f"Swagger docs returned {r.status_code}"
        print(f"[OK] FastAPI interactive documentation (/docs): {r.status_code}")
    except Exception as e:
        print(f"[FAIL] Swagger docs check failed: {e}")
        sys.exit(1)

    # 3. Public Key endpoint
    try:
        r = httpx.get(f"{BACKEND_URL}/api/public-key", timeout=5.0)
        assert r.status_code == 200, f"Public key returned {r.status_code}"
        data = r.json()
        print(f"[OK] Server Ed25519 public key endpoint: algorithm={data['algorithm']}, key_length={len(data['public_key_hex'])}")
    except Exception as e:
        print(f"[FAIL] Public key endpoint failed: {e}")
        sys.exit(1)

    # 4. Frontend proxy check
    try:
        r = httpx.get(f"{FRONTEND_URL}/api/health", timeout=5.0)
        assert r.status_code == 200, f"Frontend proxy returned {r.status_code}"
        print(f"[OK] Frontend Vite proxy forwarding /api: {r.status_code}")
    except Exception as e:
        print(f"[WARN] Frontend Vite proxy test notice (vite may still be compiling): {e}")

    # 5. Process all 3 synthetic samples through live POST /api/tests
    samples = [
        ("sample_positive_opioid.png", "positive_opioid"),
        ("sample_positive_amphetamine.png", "positive_amphetamine"),
        ("sample_negative.png", "negative")
    ]

    for filename, expected_cls in samples:
        sample_path = DEMO_SAMPLES_DIR / filename
        if not sample_path.exists():
            print(f"[FAIL] Demo sample file missing: {sample_path}")
            sys.exit(1)

        with open(sample_path, "rb") as f:
            file_bytes = f.read()

        resp = httpx.post(
            f"{BACKEND_URL}/api/tests",
            data={
                "operator_id": f"SMOKE-TEST-{expected_cls.upper()}",
                "latitude": "28.6139",
                "longitude": "77.2090"
            },
            files={"image": (filename, file_bytes, "image/png")},
            timeout=15.0
        )

        assert resp.status_code == 201, f"POST /api/tests returned {resp.status_code}: {resp.text}"
        res_data = resp.json()
        cls_result = res_data["classification"]
        d_o = res_data["delta_e_opioid"]
        d_a = res_data["delta_e_amphetamine"]
        d_n = res_data["delta_e_negative"]
        test_id = res_data["id"]

        print(f"\n[OK] POST /api/tests ({filename}):")
        print(f"     Status:         {resp.status_code} Created")
        print(f"     ID:             {test_id}")
        print(f"     Classification: {cls_result} (Expected: {expected_cls})")
        print(f"     Delta E00:      Opioid={d_o}, Amph={d_a}, Neg={d_n}")
        print(f"     Image Hash:     {res_data['image_hash'][:16]}...")
        print(f"     Signature:      {res_data['signature'][:24]}...")

        assert cls_result == expected_cls, f"Classification mismatch: expected {expected_cls}, got {cls_result}"

        # 6. Verify signature endpoint
        v_resp = httpx.get(f"{BACKEND_URL}/api/tests/{test_id}/verify", timeout=5.0)
        assert v_resp.status_code == 200, f"Verify endpoint returned {v_resp.status_code}"
        v_data = v_resp.json()

        print(f"     Verification:   valid={v_data['valid']} (hash_match={v_data['image_hash_matches']}, sig_valid={v_data['signature_valid']})")
        assert v_data["valid"] is True, f"Digital seal verification failed: {v_data}"

    # 7. List endpoint and filtering
    list_resp = httpx.get(f"{BACKEND_URL}/api/tests?limit=10", timeout=5.0)
    assert list_resp.status_code == 200
    list_data = list_resp.json()
    print(f"\n[OK] GET /api/tests returned {list_data['total']} total records in ledger.")

    print("\n" + "=" * 60)
    print("ALL LIVE SMOKE TESTS PASSED WITH 100% SUCCESS!")
    print("=" * 60)

if __name__ == "__main__":
    run_smoke_tests()
