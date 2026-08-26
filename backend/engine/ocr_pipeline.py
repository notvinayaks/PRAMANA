import cv2
import numpy as np
import hashlib
import uuid
import re
from typing import Dict, Any
import easyocr
from engine.models import VisualProof, NormalizedEvidenceItem

# Initialize EasyOCR reader (CPU mode)
ocr_engine = easyocr.Reader(['en'], gpu=False)

def parse_extracted_text(ocr_results: list, image_hash: str) -> Dict[str, NormalizedEvidenceItem]:
    evidence = {}
    
    if not ocr_results:
        return evidence
        
    full_text = " ".join([item[1] for item in ocr_results]).upper()
    no_space_text = full_text.replace(' ', '')
    
    def make_proof(bbox, text, conf) -> VisualProof:
        return VisualProof(
            source_panel="FRONT_PDP",
            image_sha256=image_hash,
            bounding_box=bbox,
            raw_ocr_text=text,
            ocr_confidence=conf
        )
        
    def calc_height_mm(bbox) -> float:
        try:
            h_px = abs(bbox[2][1] - bbox[1][1])
            return round(h_px * 0.0846, 2)
        except:
            return 1.5

    def create_item(field_type, raw_value, numeric=None, unit=None, bbox=[[0,0],[0,0],[0,0],[0,0]]):
        return NormalizedEvidenceItem(
            evidence_id=str(uuid.uuid4()),
            field_type=field_type,
            raw_value=raw_value,
            numeric_value=numeric,
            statutory_unit=unit,
            visual_proof=make_proof(bbox, raw_value, 0.90),
            measured_font_height_mm=calc_height_mm(bbox)
        )

    # 1. MRP
    mrp_match = re.search(r'(?:MRP|MR\.P|M\.R\.P|RS|INR|₹)[A-Z\.\:\-\=]*([0-9]+\.?[0-9]*)', no_space_text)
    if mrp_match:
        val_str = mrp_match.group(1)
        bbox = [[0,0],[0,0],[0,0],[0,0]]
        for item in ocr_results:
            if val_str in item[1].replace(' ', ''):
                bbox = item[0]
                break
        evidence["mrp"] = create_item("mrp", mrp_match.group(0), float(val_str), None, bbox)
        
    # 2. Net Quantity
    qty_match = re.search(r'(?:NET|WT|QTY|WEIGHT|VOLUME|CONTENT)?[A-Z\.\:\-\=]*([0-9]+\.?[0-9]*)(G|KG|ML|L|N)(?![A-Z])', no_space_text)
    if qty_match:
        val_str = qty_match.group(1)
        unit = qty_match.group(2).lower()
        bbox = [[0,0],[0,0],[0,0],[0,0]]
        for item in ocr_results:
            if val_str in item[1].replace(' ', ''):
                bbox = item[0]
                break
        evidence["net_quantity"] = create_item("net_quantity", qty_match.group(0), float(val_str), unit, bbox)
            
    # 3. USP
    usp_match = re.search(r'(?:USP|RS\.?|UNITSALEPRICE)[A-Z\.\:\-\=]*([0-9]+\.?[0-9]*)/(G|KG|ML|L)(?![A-Z])', no_space_text)
    if usp_match:
        val_str = usp_match.group(1)
        bbox = [[0,0],[0,0],[0,0],[0,0]]
        for item in ocr_results:
            if val_str in item[1].replace(' ', ''):
                bbox = item[0]
                break
        evidence["unit_sale_price"] = create_item("unit_sale_price", usp_match.group(0), float(val_str), usp_match.group(2).lower(), bbox)
        
    # 4. Manufacturer/Packer (Aggregated by keywords)
    mfg_text = []
    mfg_bbox = None
    for item in ocr_results:
        text = item[1].upper()
        if any(kw in text for kw in ["MFD", "MANUFACTUR", "PACKED", "MARKETED", "LTD", "PVT", "LIMITED"]):
            mfg_text.append(text)
            if not mfg_bbox: mfg_bbox = item[0]
    if mfg_text:
        evidence["manufacturer"] = create_item("manufacturer", " ".join(mfg_text)[:100], None, None, mfg_bbox)
        
    # 5. Month of Packing
    pkd_match = re.search(r'(?:PKD|MFD|PACKEDON|DATE|USEBY|EXP)[A-Z\.\:\-\=]*([0-9]{1,2}[/\-\.][0-9]{2,4}|[A-Z]{3}[0-9]{2,4})', no_space_text)
    if pkd_match:
        val_str = pkd_match.group(1)
        bbox = [[0,0],[0,0],[0,0],[0,0]]
        for item in ocr_results:
            if val_str in item[1].replace(' ', ''):
                bbox = item[0]
                break
        evidence["month_of_packing"] = create_item("month_of_packing", pkd_match.group(0), None, None, bbox)
        
    # 6. Consumer Care (Aggregated by keywords)
    cc_text = []
    cc_bbox = None
    for item in ocr_results:
        text = item[1].upper()
        if any(kw in text for kw in ["CARE", "EMAIL", "CALL", "CONTACT", "CONSUMER", "TOLL", "@"]):
            cc_text.append(text)
            if not cc_bbox: cc_bbox = item[0]
    if cc_text:
        evidence["consumer_care"] = create_item("consumer_care", " ".join(cc_text)[:100], None, None, cc_bbox)
        
    return evidence

def process_image(image_bytes: bytes) -> Dict[str, NormalizedEvidenceItem]:
    image_hash = hashlib.sha256(image_bytes).hexdigest()
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        raise ValueError("Invalid image file")
        
    # Run EasyOCR
    result = ocr_engine.readtext(img)
    
    return parse_extracted_text(result, image_hash)
