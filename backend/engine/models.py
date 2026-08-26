from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class VisualProof(BaseModel):
    source_panel: str
    image_sha256: str
    bounding_box: List[List[float]]
    raw_ocr_text: str
    ocr_confidence: float

class NormalizedEvidenceItem(BaseModel):
    evidence_id: str
    field_type: str
    raw_value: str
    numeric_value: Optional[float] = None
    statutory_unit: Optional[str] = None
    visual_proof: VisualProof
    measured_font_height_mm: Optional[float] = None
    is_officer_overridden: bool = False
    officer_override_value: Optional[str] = None

class InspectionResponse(BaseModel):
    id: str
    timestamp: str
    is_compliant: bool
    image_path: Optional[str] = None
    mrp: Optional[NormalizedEvidenceItem]
    net_quantity: Optional[NormalizedEvidenceItem]
    unit_sale_price: Optional[NormalizedEvidenceItem]
    manufacturer: Optional[NormalizedEvidenceItem] = None
    month_of_packing: Optional[NormalizedEvidenceItem] = None
    consumer_care: Optional[NormalizedEvidenceItem] = None
    rule_6_compliant: bool
    rule_13_compliant: bool
    rule_5_compliant: bool
    rule_7_compliant: bool = True
    feedback: List[str]
