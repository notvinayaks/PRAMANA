import uuid
import json
import os
from datetime import datetime
from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import Response
from sqlalchemy.orm import Session

from engine.ocr_pipeline import process_image
from engine.rule_engine import evaluate_rules
from engine.models import InspectionResponse
from engine.database import engine, Base, get_db
from engine.db_models import User, InspectionRecord
from engine.auth import get_password_hash, verify_password, create_access_token, get_current_user
from engine.pdf_generator import generate_inspection_pdf

# Initialize DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="PRAMANA Inspection API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Seed a default admin user for the hackathon prototype if not exists
@app.on_event("startup")
def startup_event():
    db = next(get_db())
    if not db.query(User).filter(User.username == "admin").first():
        hashed = get_password_hash("password123")
        db.add(User(username="admin", hashed_password=hashed, role="admin"))
        db.commit()

@app.post("/api/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.username, "role": user.role})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/inspect", response_model=InspectionResponse)
async def inspect_package(
    image: UploadFile = File(...), 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user) # Require auth for inspection
):
    image_bytes = await image.read()
    evidence = process_image(image_bytes)
    
    rule_6, rule_13, rule_5, rule_7, feedback = evaluate_rules(evidence)
    
    is_compliant = len(feedback) == 0
    inspection_id = str(uuid.uuid4())
    timestamp = datetime.utcnow().isoformat() + "Z"
    
    image_path = os.path.join("uploads", f"{inspection_id}.jpg")
    os.makedirs("uploads", exist_ok=True)
    with open(image_path, "wb") as f:
        f.write(image_bytes)
    
    response_data = {
        "id": inspection_id,
        "timestamp": timestamp,
        "is_compliant": is_compliant,
        "image_path": image_path,
        "mrp": evidence.get("mrp"),
        "net_quantity": evidence.get("net_quantity"),
        "unit_sale_price": evidence.get("unit_sale_price"),
        "manufacturer": evidence.get("manufacturer"),
        "month_of_packing": evidence.get("month_of_packing"),
        "consumer_care": evidence.get("consumer_care"),
        "rule_6_compliant": rule_6,
        "rule_13_compliant": rule_13,
        "rule_5_compliant": rule_5,
        "rule_7_compliant": rule_7,
        "feedback": feedback
    }
    
    # Store in database
    evidence_dict = {k: v.dict() for k, v in evidence.items() if v}
    
    db_record = InspectionRecord(
        id=inspection_id,
        officer_id=current_user.id,
        is_compliant=is_compliant,
        violations=json.dumps(feedback),
        evidence_json=json.dumps(evidence_dict),
        image_path=image_path
    )
    db.add(db_record)
    db.commit()
    
    return InspectionResponse(**response_data)

@app.get("/api/inspections")
def get_inspections(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Returns inspection history for dashboard
    records = db.query(InspectionRecord).order_by(InspectionRecord.timestamp.desc()).all()
    
    results = []
    for r in records:
        results.append({
            "id": r.id,
            "timestamp": r.timestamp,
            "officer_id": r.officer_id,
            "is_compliant": r.is_compliant,
            "violations": json.loads(r.violations) if r.violations else []
        })
    return results

from pydantic import BaseModel
from typing import Optional

class EditInspectionRequest(BaseModel):
    mrp: Optional[str] = None
    net_quantity: Optional[str] = None
    unit_sale_price: Optional[str] = None
    manufacturer: Optional[str] = None
    month_of_packing: Optional[str] = None
    consumer_care: Optional[str] = None

@app.put("/api/inspections/{inspection_id}", response_model=InspectionResponse)
def edit_inspection(inspection_id: str, payload: EditInspectionRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = db.query(InspectionRecord).filter(InspectionRecord.id == inspection_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Inspection not found")
        
    evidence_data = json.loads(record.evidence_json) if record.evidence_json else {}
    
    for field, new_val in payload.dict(exclude_unset=True).items():
        if new_val:
            if field not in evidence_data:
                evidence_data[field] = {
                    "evidence_id": "manual",
                    "field_type": field,
                    "raw_value": new_val,
                    "numeric_value": None,
                    "statutory_unit": None,
                    "visual_proof": None,
                    "measured_font_height_mm": 2.0
                }
            else:
                evidence_data[field]["raw_value"] = new_val
                
    from engine.models import NormalizedEvidenceItem
    parsed_evidence = {k: NormalizedEvidenceItem(**v) for k, v in evidence_data.items()}
    
    rule_6, rule_13, rule_5, rule_7, feedback = evaluate_rules(parsed_evidence)
    is_compliant = len(feedback) == 0
    
    record.evidence_json = json.dumps(evidence_data)
    record.violations = json.dumps(feedback)
    record.is_compliant = is_compliant
    db.commit()
    
    return InspectionResponse(
        id=record.id,
        timestamp=record.timestamp.isoformat() if hasattr(record.timestamp, 'isoformat') else str(record.timestamp),
        is_compliant=is_compliant,
        image_path=record.image_path,
        mrp=parsed_evidence.get("mrp"),
        net_quantity=parsed_evidence.get("net_quantity"),
        unit_sale_price=parsed_evidence.get("unit_sale_price"),
        manufacturer=parsed_evidence.get("manufacturer"),
        month_of_packing=parsed_evidence.get("month_of_packing"),
        consumer_care=parsed_evidence.get("consumer_care"),
        rule_6_compliant=rule_6,
        rule_13_compliant=rule_13,
        rule_5_compliant=rule_5,
        rule_7_compliant=rule_7,
        feedback=feedback
    )

@app.get("/api/inspections/{inspection_id}/pdf")
def get_inspection_pdf(inspection_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = db.query(InspectionRecord).filter(InspectionRecord.id == inspection_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Inspection not found")
        
    # Reconstruct a real InspectionResponse to pass to the PDF generator
    evidence_data = json.loads(record.evidence_json) if record.evidence_json else {}
    
    dummy_response = InspectionResponse(
        id=record.id,
        timestamp=record.timestamp.isoformat() if hasattr(record.timestamp, 'isoformat') else str(record.timestamp),
        is_compliant=record.is_compliant,
        image_path=record.image_path,
        mrp=evidence_data.get("mrp"),
        net_quantity=evidence_data.get("net_quantity"),
        unit_sale_price=evidence_data.get("unit_sale_price"),
        manufacturer=evidence_data.get("manufacturer"),
        month_of_packing=evidence_data.get("month_of_packing"),
        consumer_care=evidence_data.get("consumer_care"),
        rule_6_compliant=True,
        rule_13_compliant=True,
        rule_5_compliant=True,
        rule_7_compliant=True,
        feedback=json.loads(record.violations) if record.violations else []
    )
    
    pdf_bytes = generate_inspection_pdf(dummy_response)
    
    return Response(content=pdf_bytes, media_type="application/pdf", headers={
        "Content-Disposition": f"attachment; filename=inspection_{inspection_id}.pdf"
    })
