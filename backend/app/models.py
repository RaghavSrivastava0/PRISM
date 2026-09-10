import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, DateTime, Text
from app.database import Base

def generate_uuid() -> str:
    return str(uuid.uuid4())

def utc_now():
    return datetime.now(timezone.utc)

class TestRecord(Base):
    __tablename__ = "test_records"
    __test__ = False

    id = Column(String(36), primary_key=True, default=generate_uuid)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    operator_id = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    image_path = Column(Text, nullable=False)
    corrected_image_path = Column(Text, nullable=False)
    image_hash = Column(String(64), nullable=False)
    classification = Column(String(50), nullable=False)
    delta_e_opioid = Column(Float, nullable=False)
    delta_e_amphetamine = Column(Float, nullable=False)
    delta_e_negative = Column(Float, nullable=False)
    canonical_payload = Column(Text, nullable=False)
    signature = Column(Text, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "operator_id": self.operator_id,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "image_path": self.image_path,
            "corrected_image_path": self.corrected_image_path,
            "image_hash": self.image_hash,
            "classification": self.classification,
            "delta_e_opioid": self.delta_e_opioid,
            "delta_e_amphetamine": self.delta_e_amphetamine,
            "delta_e_negative": self.delta_e_negative,
            "canonical_payload": self.canonical_payload,
            "signature": self.signature
        }
