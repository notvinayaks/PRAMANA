import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from engine.models import InspectionResponse

def generate_inspection_pdf(inspection: InspectionResponse) -> bytes:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 750, "PRAMANA - Legal Metrology Compliance Report")
    
    c.setFont("Helvetica", 12)
    c.drawString(100, 720, f"Inspection ID: {inspection.id}")
    c.drawString(100, 700, f"Timestamp: {inspection.timestamp}")
    c.drawString(100, 680, f"Status: {'COMPLIANT' if inspection.is_compliant else 'NON-COMPLIANT'}")
    
    y = 640
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, y, "Violations Detected:")
    y -= 20
    
    c.setFont("Helvetica", 12)
    if not inspection.violations:
        c.drawString(120, y, "None. The product complies with Rules 5, 6, 7 and 13.")
    else:
        for v in inspection.violations:
            c.drawString(120, y, f"- {v}")
            y -= 20
            if y < 100:
                c.showPage()
                c.setFont("Helvetica", 12)
                y = 750
    
    y -= 20
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, y, "Extracted Evidence:")
    y -= 20
    c.setFont("Helvetica", 10)
    
    for key, ev in inspection.evidence.items():
        if ev:
            c.drawString(120, y, f"{key.upper()}: {ev.raw_value} (Normalized: {ev.numeric_value} {ev.statutory_unit or ''})")
            y -= 15
            
    c.showPage()
    c.save()
    
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
