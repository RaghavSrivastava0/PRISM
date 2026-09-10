import json
import pytest
from app.crypto.hashing import compute_sha256
from app.crypto.signing import (
    create_canonical_payload,
    sign_payload,
    verify_signature,
    get_public_key,
    get_public_key_pem
)

def test_sha256_determinism():
    data = b"PRISM presumptive drug testing tamper-evident image data"
    hash1 = compute_sha256(data)
    hash2 = compute_sha256(data)
    assert hash1 == hash2
    assert len(hash1) == 64

    # Different data yields different hash
    data_tampered = b"PRISM presumptive drug testing tamper-evident image data altered"
    hash_tampered = compute_sha256(data_tampered)
    assert hash1 != hash_tampered

def test_canonical_payload_determinism():
    payload1 = create_canonical_payload(
        image_hash="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        timestamp="2026-09-11T12:00:00Z",
        latitude=28.6139,
        longitude=77.2090,
        operator_id="OFFICER-42",
        classification="positive_opioid"
    )
    payload2 = create_canonical_payload(
        image_hash="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        timestamp="2026-09-11T12:00:00Z",
        latitude=28.6139,
        longitude=77.2090,
        operator_id="OFFICER-42",
        classification="positive_opioid"
    )
    assert payload1 == payload2
    # Verify no unneeded whitespace between separators
    assert ", " not in payload1
    assert ": " not in payload1
    # Verify sorted keys
    parsed = json.loads(payload1)
    keys = list(parsed.keys())
    assert keys == sorted(keys)

def test_ed25519_sign_and_verify_roundtrip():
    payload = create_canonical_payload(
        image_hash="abc123def456",
        timestamp="2026-09-11T12:00:00Z",
        latitude=19.0760,
        longitude=72.8777,
        operator_id="OFFICER-99",
        classification="positive_amphetamine"
    )

    signature_hex = sign_payload(payload)
    assert isinstance(signature_hex, str)
    assert len(signature_hex) == 128  # Ed25519 signature is 64 bytes -> 128 hex chars

    # Verification must succeed
    is_valid = verify_signature(payload, signature_hex)
    assert is_valid is True

def test_ed25519_tampered_payload_fails():
    payload = create_canonical_payload(
        image_hash="abc123def456",
        timestamp="2026-09-11T12:00:00Z",
        latitude=19.0760,
        longitude=72.8777,
        operator_id="OFFICER-99",
        classification="positive_amphetamine"
    )
    signature_hex = sign_payload(payload)

    # Tamper with operator ID
    tampered_payload = create_canonical_payload(
        image_hash="abc123def456",
        timestamp="2026-09-11T12:00:00Z",
        latitude=19.0760,
        longitude=72.8777,
        operator_id="OFFICER-TAMPERED",
        classification="positive_amphetamine"
    )

    is_valid = verify_signature(tampered_payload, signature_hex)
    assert is_valid is False

def test_ed25519_tampered_signature_fails():
    payload = create_canonical_payload(
        image_hash="abc123def456",
        timestamp="2026-09-11T12:00:00Z",
        latitude=19.0760,
        longitude=72.8777,
        operator_id="OFFICER-99",
        classification="positive_amphetamine"
    )
    signature_hex = sign_payload(payload)

    # Corrupt last hex character
    tampered_sig = signature_hex[:-1] + ("0" if signature_hex[-1] != "0" else "1")
    is_valid = verify_signature(payload, tampered_sig)
    assert is_valid is False

def test_public_key_export():
    pem = get_public_key_pem()
    assert "BEGIN PUBLIC KEY" in pem
    assert "END PUBLIC KEY" in pem
