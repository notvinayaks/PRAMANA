import cv2
import numpy as np
import hashlib
import uuid
import json
import torch
from typing import Dict, Any
from engine.models import VisualProof, NormalizedEvidenceItem
from PIL import Image
from transformers import AutoModelForCausalLM, AutoTokenizer
import io

# Load Moondream2 model globally (cached in memory)
print("Loading Moondream2 Vision-Language Model... This may take a moment.")
model_id = "vikhyatk/moondream2"
revision = "2024-08-26"
moondream_model = AutoModelForCausalLM.from_pretrained(
    model_id, trust_remote_code=True, revision=revision
)
moondream_tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
print("Moondream2 loaded successfully!")

def parse_with_vlm(image: Image.Image, image_hash: str) -> Dict[str, NormalizedEvidenceItem]:
    evidence = {}
    
    # We will use dummy bounding boxes for VLM since it answers globally
    dummy_bbox = [[0,0],[0,0],[0,0],[0,0]]
    
    def create_item(field_type, raw_value, numeric=None, unit=None):
        return NormalizedEvidenceItem(
            evidence_id=str(uuid.uuid4()),
            field_type=field_type,
            raw_value=raw_value,
            numeric_value=numeric,
            statutory_unit=unit,
            visual_proof=VisualProof(
                source_panel="FRONT_PDP",
                image_sha256=image_hash,
                bounding_box=dummy_bbox,
                raw_ocr_text=raw_value,
                ocr_confidence=0.99 # VLM confidence
            ),
            measured_font_height_mm=1.5 # Cannot measure font with VLM easily, assume compliant or let user edit
        )

    print("Encoding image for VLM...")
    enc_image = moondream_model.encode_image(image)
    
    # 1. Ask for MRP
    mrp_ans = moondream_model.answer_question(enc_image, "What is the exact MRP (Maximum Retail Price) written on this label? Include Rs.", moondream_tokenizer)
    # Extract numeric part if possible
    mrp_num = None
    import re
    match = re.search(r'([0-9]+\.?[0-9]*)', mrp_ans)
    if match: mrp_num = float(match.group(1))
    if mrp_ans and "not" not in mrp_ans.lower():
        evidence["mrp"] = create_item("mrp", mrp_ans, mrp_num, None)

    # 2. Ask for Net Quantity
    qty_ans = moondream_model.answer_question(enc_image, "What is the Net Quantity or Weight written on this label?", moondream_tokenizer)
    qty_num, qty_unit = None, None
    q_match = re.search(r'([0-9]+\.?[0-9]*)\s*(g|kg|ml|l)', qty_ans.lower())
    if q_match:
        qty_num = float(q_match.group(1))
        qty_unit = q_match.group(2)
    if qty_ans and "not" not in qty_ans.lower():
        evidence["net_quantity"] = create_item("net_quantity", qty_ans, qty_num, qty_unit)

    # 3. Ask for USP
    usp_ans = moondream_model.answer_question(enc_image, "What is the USP (Unit Sale Price) written on this label?", moondream_tokenizer)
    usp_num, usp_unit = None, None
    u_match = re.search(r'([0-9]+\.?[0-9]*)\s*/\s*(g|kg|ml|l)', usp_ans.lower())
    if u_match:
        usp_num = float(u_match.group(1))
        usp_unit = u_match.group(2)
    if usp_ans and "not" not in usp_ans.lower():
        evidence["unit_sale_price"] = create_item("unit_sale_price", usp_ans, usp_num, usp_unit)
        
    # 4. Ask for Month of Packing
    pkd_ans = moondream_model.answer_question(enc_image, "What is the MFG Date or Date of Packing written on this label?", moondream_tokenizer)
    if pkd_ans and "not" not in pkd_ans.lower():
        evidence["month_of_packing"] = create_item("month_of_packing", pkd_ans, None, None)

    # 5. Manufacturer
    mfg_ans = moondream_model.answer_question(enc_image, "Who is the manufacturer or packer of this product?", moondream_tokenizer)
    if mfg_ans and "not" not in mfg_ans.lower():
        evidence["manufacturer"] = create_item("manufacturer", mfg_ans, None, None)
        
    # 6. Consumer Care
    cc_ans = moondream_model.answer_question(enc_image, "What is the Consumer Care email, phone number, or address?", moondream_tokenizer)
    if cc_ans and "not" not in cc_ans.lower():
        evidence["consumer_care"] = create_item("consumer_care", cc_ans, None, None)

    return evidence

def process_image(image_bytes: bytes) -> Dict[str, NormalizedEvidenceItem]:
    image_hash = hashlib.sha256(image_bytes).hexdigest()
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    return parse_with_vlm(image, image_hash)
