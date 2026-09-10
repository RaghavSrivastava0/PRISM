import os
import json
from typing import Optional, Tuple
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
from app.config import PRIVATE_KEY_PATH, PUBLIC_KEY_PATH

def init_keys() -> Tuple[ed25519.Ed25519PrivateKey, ed25519.Ed25519PublicKey]:
    """
    Initializes Ed25519 key pair on disk if not already present,
    or loads existing keys.
    """
    PRIVATE_KEY_PATH.parent.mkdir(parents=True, exist_ok=True)

    if not PRIVATE_KEY_PATH.exists() or not PUBLIC_KEY_PATH.exists():
        private_key = ed25519.Ed25519PrivateKey.generate()
        public_key = private_key.public_key()

        # Write private key
        pem_private = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        with open(PRIVATE_KEY_PATH, "wb") as f:
            f.write(pem_private)

        # Write public key
        pem_public = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        with open(PUBLIC_KEY_PATH, "wb") as f:
            f.write(pem_public)

        return private_key, public_key

    # Load existing
    with open(PRIVATE_KEY_PATH, "rb") as f:
        private_key = serialization.load_pem_private_key(f.read(), password=None)

    with open(PUBLIC_KEY_PATH, "rb") as f:
        public_key = serialization.load_pem_public_key(f.read())

    return private_key, public_key

def get_private_key() -> ed25519.Ed25519PrivateKey:
    priv, _ = init_keys()
    return priv

def get_public_key() -> ed25519.Ed25519PublicKey:
    _, pub = init_keys()
    return pub

def get_public_key_pem() -> str:
    pub = get_public_key()
    return pub.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode("utf-8")

def get_public_key_raw_bytes() -> bytes:
    pub = get_public_key()
    return pub.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )

def format_utc_timestamp(dt) -> str:
    """
    Standardizes datetime object or ISO string to canonical ISO 8601 UTC string (+00:00).
    """
    if isinstance(dt, str):
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(dt)
        except Exception:
            return dt

    from datetime import timezone
    if getattr(dt, "tzinfo", None) is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat()

def create_canonical_payload(
    image_hash: str,
    timestamp: str,
    latitude: Optional[float],
    longitude: Optional[float],
    operator_id: str,
    classification: str
) -> str:
    """
    Constructs the canonical JSON payload for signing.
    Strictly formatted with sort_keys=True and separators=(',', ':')
    to ensure byte-for-byte reproducibility across all clients and verifiers.
    """
    payload_dict = {
        "classification": classification,
        "image_hash": image_hash,
        "latitude": latitude,
        "longitude": longitude,
        "operator_id": operator_id,
        "timestamp": timestamp
    }
    return json.dumps(payload_dict, sort_keys=True, separators=(",", ":"))

def sign_payload(canonical_payload: str) -> str:
    """
    Signs the UTF-8 bytes of canonical_payload using server's Ed25519 private key.
    Returns the signature as a hex string.
    """
    private_key = get_private_key()
    signature_bytes = private_key.sign(canonical_payload.encode("utf-8"))
    return signature_bytes.hex()

def verify_signature(
    canonical_payload: str,
    signature_hex: str,
    public_key: Optional[ed25519.Ed25519PublicKey] = None
) -> bool:
    """
    Verifies that signature_hex was created by public_key over canonical_payload.
    """
    if public_key is None:
        public_key = get_public_key()

    try:
        sig_bytes = bytes.fromhex(signature_hex)
        public_key.verify(sig_bytes, canonical_payload.encode("utf-8"))
        return True
    except (InvalidSignature, ValueError):
        return False
