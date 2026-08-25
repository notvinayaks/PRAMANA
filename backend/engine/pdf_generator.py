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
    if not inspection.feedback:
        c.drawString(120, y, "None. The product complies with all evaluated Rules (5, 6, 7, 13).")
    else:
        for v in inspection.feedback:
            # simple text wrapping workaround by taking substrings
            c.drawString(120, y, f"- {v[:80]}")
            y -= 20
            if y < 100:
                c.showPage()
                c.setFont("Helvetica", 12)
                y = 750
    
    y -= 30
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, y, "Extracted Evidence:")
    y -= 20
    c.setFont("Helvetica", 10)
    
    evidence_fields = {
        "MRP": inspection.mrp,
        "Net Quantity": inspection.net_quantity,
        "Unit Sale Price": inspection.unit_sale_price,
        "Manufacturer": inspection.manufacturer,
        "Month of Packing": inspection.month_of_packing,
        "Consumer Care": inspection.consumer_care,
    }
    
    for key, ev in evidence_fields.items():
        if ev:
            c.drawString(120, y, f"{key}: {ev.raw_value} (Font height: {ev.measured_font_height_mm}mm)")
            y -= 15
            
    c.showPage()
    c.save()
    
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
