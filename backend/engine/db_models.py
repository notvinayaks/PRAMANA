from sqlalchemy import Column, Integer, String, Float, Boolean, Text, ForeignKey, DateTime
from sqlalchemy.sql import func
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="officer")

class InspectionRecord(Base):
    __tablename__ = "inspections"
    id = Column(String, primary_key=True, index=True) # UUID
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    officer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    is_compliant = Column(Boolean, default=False)
    violations = Column(Text, nullable=True) # JSON string of violations
    evidence_json = Column(String, nullable=True) # JSON dict of NormalizedEvidenceItem
    image_path = Column(String, nullable=True) # Path to saved uploaded image
