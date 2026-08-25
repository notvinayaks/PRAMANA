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

def apply_dot_matrix_dilation(img: np.ndarray) -> np.ndarray:
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Create an elliptical kernel for dot matrix bridging
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    
    # Dilate to connect broken ink dots
    inverted = cv2.bitwise_not(gray)
    dilated = cv2.dilate(inverted, kernel, iterations=1)
    restored = cv2.bitwise_not(dilated)
    
    # Merge back to BGR
    return cv2.cvtColor(restored, cv2.COLOR_GRAY2BGR)

def parse_extracted_text(ocr_results: list, image_hash: str) -> Dict[str, NormalizedEvidenceItem]:
    evidence = {}
    
    if not ocr_results:
        return evidence
        
    full_text = " ".join([item[1] for item in ocr_results]).upper()
    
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
            # bbox is [[x1,y1], [x2,y1], [x2,y2], [x1,y2]]
            h_px = abs(bbox[2][1] - bbox[1][1])
            # Approximate 300 DPI: 1 px = ~0.0846 mm
            return round(h_px * 0.0846, 2)
        except:
            return 1.5

    # Base helper to create an item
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

    # 1. MRP (Handle M.R.P., M R P, RS, INR, etc)
    mrp_match = re.search(r'(?:M\.?R\.?P\.?|RS\.?|INR|₹)\s*[:\-]?\s*(?:RS\.?)?\s*([0-9]+\.?[0-9]*)', full_text.replace(' ', ''))
    if not mrp_match:
        # fallback with spaces
        mrp_match = re.search(r'(?:MRP|RS|INR)\s*[:\-]?\s*([0-9]+\.?[0-9]*)', full_text)
        
    if mrp_match:
        bbox = [[0,0],[0,0],[0,0],[0,0]]
        for item in ocr_results:
            text_upper = item[1].upper().replace(' ', '')
            if 'MRP' in text_upper or 'RS' in text_upper or mrp_match.group(1) in text_upper:
                bbox = item[0]
                break
        evidence["mrp"] = create_item("mrp", mrp_match.group(0), float(mrp_match.group(1)), None, bbox)
        
    # 2. Net Quantity (Handle NET WT, QTY, etc)
    qty_match = re.search(r'(?:NET|WT|QTY|QUANTITY)?\s*[:\-]?\s*([0-9]+\.?[0-9]*)\s*(G|KG|ML|L|N)\b', full_text)
    if qty_match:
        bbox = [[0,0],[0,0],[0,0],[0,0]]
        for item in ocr_results:
            if qty_match.group(1) in item[1].upper():
                bbox = item[0]
                break
        evidence["net_quantity"] = create_item("net_quantity", qty_match.group(0), float(qty_match.group(1)), qty_match.group(2).lower(), bbox)
            
    # 3. USP
    usp_match = re.search(r'(?:USP|RS\.?|UNIT SALE PRICE)\s*[:\-]?\s*([0-9]+\.?[0-9]*)\s*/\s*(G|KG|ML|L)', full_text)
    if usp_match:
        bbox = [[0,0],[0,0],[0,0],[0,0]]
        for item in ocr_results:
            if usp_match.group(1) in item[1].upper():
                bbox = item[0]
                break
        evidence["unit_sale_price"] = create_item("unit_sale_price", usp_match.group(0), float(usp_match.group(1)), usp_match.group(2).lower(), bbox)
        
    # 4. Manufacturer/Packer
    mfg_match = re.search(r'(?:MFD|MANUFACTURED|PACKED|MARKETED)[A-Z0-9\s,\.\-]+(?:LTD|LIMITED|INC|CO|COMPANY)', full_text)
    if not mfg_match:
        mfg_match = re.search(r'(?:MFD BY|PACKED BY)[A-Z0-9\s,\.]+', full_text)
        
    if mfg_match:
        bbox = [[0,0],[0,0],[0,0],[0,0]]
        for item in ocr_results:
            if "MFD" in item[1].upper() or "PACKED" in item[1].upper() or "LTD" in item[1].upper():
                bbox = item[0]
                break
        evidence["manufacturer"] = create_item("manufacturer", mfg_match.group(0)[:80], None, None, bbox)
        
    # 5. Month of Packing
    pkd_match = re.search(r'(?:PKD|MFD|PACKED ON|DATE|USE BY|EXP)\s*[:\-]?\s*([0-9]{1,2}[/\-\.][0-9]{2,4}|[A-Z]{3}\s*[0-9]{2,4})', full_text)
    if pkd_match:
        bbox = [[0,0],[0,0],[0,0],[0,0]]
        for item in ocr_results:
            if pkd_match.group(1) in item[1].upper():
                bbox = item[0]
                break
        evidence["month_of_packing"] = create_item("month_of_packing", pkd_match.group(0), None, None, bbox)
        
    # 6. Consumer Care
    cc_match = re.search(r'(?:CUSTOMER CARE|TOLL FREE|EMAIL|CONSUMER|CALL|CONTACT)[A-Z0-9\s@\.\-]+', full_text)
    if cc_match:
        bbox = [[0,0],[0,0],[0,0],[0,0]]
        for item in ocr_results:
            if "CARE" in item[1].upper() or "EMAIL" in item[1].upper() or "@" in item[1]:
                bbox = item[0]
                break
        evidence["consumer_care"] = create_item("consumer_care", cc_match.group(0)[:60], None, None, bbox)
        
    return evidence

def process_image(image_bytes: bytes) -> Dict[str, NormalizedEvidenceItem]:
    image_hash = hashlib.sha256(image_bytes).hexdigest()
    
    # Convert bytes to numpy array
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        raise ValueError("Invalid image file")
        
    # Run EasyOCR directly on original image (dilation corrupts text for EasyOCR)
    result = ocr_engine.readtext(img)
    
    # Parse the results into the Data Contract
    evidence = parse_extracted_text(result, image_hash)
    return evidence
