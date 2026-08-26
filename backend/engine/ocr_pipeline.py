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

    # Token Stream Analysis: Window of 3 tokens
    for i in range(len(ocr_results)):
        window = ocr_results[i:i+3]
        combined_text = "".join([t[1] for t in window]).upper().replace(' ', '')
        bbox = window[0][0]
        raw_combined = " ".join([t[1] for t in window])
        
        # 1. Net Quantity
        if "net_quantity" not in evidence:
            # If the current token suggests quantity
            if any(kw in window[0][1].upper().replace(' ','') for kw in ["NET", "WT", "QTY", "WEIGHT", "VOLUME", "CONTENT"]):
                qty_match = re.search(r'([0-9]+\.?[0-9]*)(G|KG|ML|L|N)', combined_text)
                if qty_match:
                    evidence["net_quantity"] = create_item("net_quantity", raw_combined[:50], float(qty_match.group(1)), qty_match.group(2).lower(), bbox)
            # Or if it's just a raw quantity standing alone (e.g., 120g)
            elif "net_quantity" not in evidence:
                alone_match = re.search(r'^([0-9]+\.?[0-9]*)(G|KG|ML|L)$', window[0][1].upper().replace(' ',''))
                if alone_match:
                    evidence["net_quantity"] = create_item("net_quantity", window[0][1], float(alone_match.group(1)), alone_match.group(2).lower(), bbox)

        # 2. MRP
        if "mrp" not in evidence:
            mrp_match = re.search(r'(?:MRP|MR\.P|M\.R\.P|RS|INR|₹)[^\d]{0,5}([0-9]+\.?[0-9]*)', combined_text)
            if mrp_match:
                evidence["mrp"] = create_item("mrp", raw_combined[:50], float(mrp_match.group(1)), None, bbox)
                
        # 3. USP
        if "unit_sale_price" not in evidence:
            usp_match = re.search(r'(?:USP|RS)[^\d]{0,5}([0-9]+\.?[0-9]*)/(G|KG|ML|L)', combined_text)
            if usp_match:
                evidence["unit_sale_price"] = create_item("unit_sale_price", raw_combined[:50], float(usp_match.group(1)), usp_match.group(2).lower(), bbox)
                
        # 5. Month of Packing
        if "month_of_packing" not in evidence:
            pkd_match = re.search(r'(?:PKD|MFD|PACKEDON|DATE|USEBY|EXP)[^\d]{0,5}([0-9]{1,2}[/\-\.][0-9]{2,4}|[A-Z]{3}[0-9]{2,4})', combined_text)
            if pkd_match:
                evidence["month_of_packing"] = create_item("month_of_packing", raw_combined[:50], None, None, bbox)

    # 4. Manufacturer & 6. Consumer Care (Aggregated globally over all tokens)
    mfg_text = []
    mfg_bbox = None
    cc_text = []
    cc_bbox = None
    
    for item in ocr_results:
        text = item[1].upper()
        if any(kw in text for kw in ["MFD", "MANUFACTUR", "PACKED", "MARKETED", "LTD", "PVT", "LIMITED"]):
            mfg_text.append(text)
            if not mfg_bbox: mfg_bbox = item[0]
            
        if any(kw in text for kw in ["CARE", "EMAIL", "CALL", "CONTACT", "CONSUMER", "TOLL", "@"]):
            cc_text.append(text)
            if not cc_bbox: cc_bbox = item[0]

    if mfg_text:
        evidence["manufacturer"] = create_item("manufacturer", " ".join(mfg_text)[:100], None, None, mfg_bbox)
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
