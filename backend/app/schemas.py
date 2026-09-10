from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

class TestRecordResponse(BaseModel):
    id: str
    created_at: datetime
    operator_id: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    image_path: str
    corrected_image_path: str
    image_hash: str
    classification: str
    delta_e_opioid: float
    delta_e_amphetamine: float
    delta_e_negative: float
    canonical_payload: str
    signature: str

    model_config = {"from_attributes": True}

class TestRecordListResponse(BaseModel):
    records: List[TestRecordResponse]
    total: int

class VerificationResponse(BaseModel):
    valid: bool
    test_id: str
    image_hash_matches: bool
    signature_valid: bool
    recomputed_payload: str
    stored_payload: str
    message: str

class PublicKeyResponse(BaseModel):
    public_key_pem: str
    public_key_hex: str
    algorithm: str = "Ed25519"

class DemoSampleInfo(BaseModel):
    id: str
    name: str
    expected_classification: str
    filename: str
    description: str
