from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from .engine.ocr_pipeline import process_image
from .engine.rule_engine import evaluate_rules
from .engine.models import InspectionResponse

app = FastAPI(title="PRAMANA Inspection API")

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "PRAMANA API is running"}

@app.post("/api/inspect", response_model=InspectionResponse)
async def inspect_package(image: UploadFile = File(...)):
    image_bytes = await image.read()
    
    # 1. Extract text via OCR (mocked for MVP)
    evidence = process_image(image_bytes)
    
    # 2. Evaluate Statutory Rules
    r6, r13, r5, feedback = evaluate_rules(evidence)
    
    # 3. Return JSON contract
    return InspectionResponse(
        mrp=evidence.get("mrp"),
        net_quantity=evidence.get("net_quantity"),
        unit_sale_price=evidence.get("unit_sale_price"),
        rule_6_compliant=r6,
        rule_13_compliant=r13,
        rule_5_compliant=r5,
        feedback=feedback
    )
