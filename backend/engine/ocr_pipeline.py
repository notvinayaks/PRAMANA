import cv2
import numpy as np
import hashlib
import uuid
import re
from typing import Dict, Any
from paddleocr import PaddleOCR
from .models import VisualProof, NormalizedEvidenceItem

# Initialize OCR engine once (CPU mode is lighter for local testing)
ocr_engine = PaddleOCR(use_angle_cls=True, lang='en', use_gpu=False, show_log=False)

def apply_dot_matrix_dilation(img: np.ndarray) -> np.ndarray:
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Create an elliptical kernel for dot matrix bridging
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    
    # Dilate to connect broken ink dots
    inverted = cv2.bitwise_not(gray)
    dilated = cv2.dilate(inverted, kernel, iterations=1)
    restored = cv2.bitwise_not(dilated)
    
    # Merge back to BGR so PaddleOCR can process it
    return cv2.cvtColor(restored, cv2.COLOR_GRAY2BGR)

def parse_extracted_text(ocr_results: list, image_hash: str) -> Dict[str, NormalizedEvidenceItem]:
    evidence = {}
    
    if not ocr_results or not ocr_results[0]:
        return evidence
        
    lines = ocr_results[0]
    
    # Flatten text for simple regex searching
    full_text = " ".join([line[1][0] for line in lines]).upper()
    
    def make_proof(bbox, text, conf) -> VisualProof:
        # PaddleOCR bbox format: [[x1,y1], [x2,y1], [x2,y2], [x1,y2]]
        return VisualProof(
            source_panel="FRONT_PDP",
            image_sha256=image_hash,
            bounding_box=bbox,
            raw_ocr_text=text,
            ocr_confidence=conf
        )
        
    # Heuristic parsing (Very basic logic for MVP)
    # Find MRP: looks for RS, INR, MRP followed by numbers
    mrp_match = re.search(r'(?:MRP|RS\.?|INR)\s*[:\-]?\s*([0-9]+\.?[0-9]*)', full_text)
    if mrp_match:
        val = mrp_match.group(1)
        evidence["mrp"] = NormalizedEvidenceItem(
            evidence_id=str(uuid.uuid4()),
            field_type="mrp",
            raw_value=mrp_match.group(0),
            numeric_value=float(val),
            visual_proof=make_proof([[0,0], [0,0], [0,0], [0,0]], mrp_match.group(0), 0.90)
        )
        
    # Find Net Quantity: looks for numbers followed by G, KG, ML, L
    qty_match = re.search(r'([0-9]+\.?[0-9]*)\s*(G|KG|ML|L|N)\b', full_text)
    if qty_match:
        val = qty_match.group(1)
        unit = qty_match.group(2).lower()
        if unit == 'g' or unit == 'kg' or unit == 'ml' or unit == 'l' or unit == 'n':
            evidence["net_quantity"] = NormalizedEvidenceItem(
                evidence_id=str(uuid.uuid4()),
                field_type="net_quantity",
                raw_value=qty_match.group(0),
                numeric_value=float(val),
                statutory_unit=unit,
                visual_proof=make_proof([[0,0], [0,0], [0,0], [0,0]], qty_match.group(0), 0.90)
            )
            
    # Find USP
    usp_match = re.search(r'(?:USP|RS\.?)\s*([0-9]+\.?[0-9]*)\s*/\s*(G|KG|ML|L)', full_text)
    if usp_match:
        val = usp_match.group(1)
        unit = usp_match.group(2).lower()
        evidence["unit_sale_price"] = NormalizedEvidenceItem(
            evidence_id=str(uuid.uuid4()),
            field_type="unit_sale_price",
            raw_value=usp_match.group(0),
            numeric_value=float(val),
            statutory_unit=unit,
            visual_proof=make_proof([[0,0], [0,0], [0,0], [0,0]], usp_match.group(0), 0.90)
        )
        
    return evidence

def process_image(image_bytes: bytes) -> Dict[str, NormalizedEvidenceItem]:
    image_hash = hashlib.sha256(image_bytes).hexdigest()
    
    # Convert bytes to numpy array
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        raise ValueError("Invalid image file")
        
    # Apply dot-matrix preprocessing
    processed_img = apply_dot_matrix_dilation(img)
    
    # Run PaddleOCR
    # result is a list of lines, each line is [box, (text, score)]
    result = ocr_engine.ocr(processed_img, cls=True)
    
    # Parse the results into the Data Contract
    evidence = parse_extracted_text(result, image_hash)
    return evidence
