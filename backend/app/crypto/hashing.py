import hashlib

def compute_sha256(data: bytes) -> str:
    """
    Computes standard SHA-256 hash of byte array, returning lowercase hex string.
    """
    h = hashlib.sha256()
    h.update(data)
    return h.hexdigest()
