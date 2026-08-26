import io
import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from engine.models import InspectionResponse

def generate_inspection_pdf(inspection: InspectionResponse) -> bytes:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Official Header
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(300, 750, "DEPARTMENT OF LEGAL METROLOGY")
    c.setFont("Helvetica", 12)
    c.drawCentredString(300, 735, "Government of India")
    c.drawCentredString(300, 720, "SHOW CAUSE NOTICE / COMPLIANCE REPORT")
    
    # Notice details
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, 680, f"Notice Ref No: {inspection.id}")
    c.drawString(50, 665, f"Date of Inspection: {inspection.timestamp}")
    c.drawString(50, 650, f"Status: {'COMPLIANT' if inspection.is_compliant else 'NON-COMPLIANT'}")
    
    # Salutation
    c.setFont("Helvetica", 11)
    c.drawString(50, 620, "To,")
    mfg = inspection.manufacturer.raw_value if inspection.manufacturer else "The Manufacturer/Packer"
    c.drawString(50, 605, mfg)
    
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 575, "Subject: Compliance Inspection under Legal Metrology (Packaged Commodities) Rules, 2011.")
    
    c.setFont("Helvetica", 11)
    c.drawString(50, 545, "Respected Sir/Madam,")
    text = (
        "An inspection of your packaged commodity was conducted. The following rules were "
        "evaluated: Rule 6 (Mandatory Declarations), Rule 7 (Font Size), and Rule 13 (Unit Symbols)."
    )
    c.drawString(50, 525, text)
    
    y = 495
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "1. Violations Detected:")
    y -= 20
    
    c.setFont("Helvetica", 10)
    if not inspection.feedback:
        c.drawString(70, y, "No violations were detected. The product is COMPLIANT.")
        y -= 20
    else:
        for v in inspection.feedback:
            c.drawString(70, y, f"- {v[:90]}")
            y -= 15
            if y < 100:
                c.showPage()
                c.setFont("Helvetica", 10)
                y = 750

    y -= 10
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "2. Extracted Evidence Summary:")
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
            c.drawString(70, y, f"{key}: {ev.raw_value} (Font height: {ev.measured_font_height_mm}mm)")
        else:
            c.drawString(70, y, f"{key}: [MISSING]")
        y -= 15
        if y < 100:
            c.showPage()
            c.setFont("Helvetica", 10)
            y = 750
            
    y -= 20
    if not inspection.is_compliant:
        c.setFont("Helvetica-Bold", 10)
        warning = "You are hereby directed to show cause within 7 days why legal action should not be initiated."
        c.drawString(50, y, warning)
        y -= 30
        
    # Draw image if it exists
    if inspection.image_path and os.path.exists(inspection.image_path):
        c.setFont("Helvetica-Bold", 11)
        c.drawString(50, y, "3. Photographic Evidence:")
        y -= 220
        # Draw image constrained to 200x200 max
        try:
            c.drawImage(inspection.image_path, 70, y, width=200, preserveAspectRatio=True, anchor='sw')
        except Exception as e:
            c.drawString(70, y + 200, f"[Image rendering failed: {e}]")
    
    c.showPage()
    c.save()
    
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
