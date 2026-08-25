# System Architecture Document (SAD)
# PRAMANA: Automated Legal Metrology Inspection & Notice Drafting Engine

*Project:* Smart India Hackathon (SIH 2026)  
*Track:* Legal Metrology & Consumer Protection  
*Team:* 1st Year Computer Science Engineering  
*Version:* 2.0 (Production Blueprint)

---

## Executive Summary

In India, every packaged commodity (from a packet of biscuits to an Amazon parcel) is legally required by the *Legal Metrology (Packaged Commodities) Rules, 2011* to display clear, accurate declarations:
* Maximum Retail Price (MRP)
* Net Quantity (Weight, Volume, or Count)
* Unit Sale Price (USP) (e.g. ₹0.20 per gram)
* Date of Manufacture / Packing / Import
* Manufacturer / Packer / Importer Name & Address
* Country of Origin
* Consumer Care Details (Phone & Email)

Currently, government *Legal Metrology Officers (LMOs)* conduct physical retail inspections manually using magnifying glasses and rulers, calculate unit prices on paper, and draft notices by hand. This manual process is slow and cannot scale to inspect millions of retail goods and e-commerce listings.

*PRAMANA* (Evidence you can trust) is a mobile-first inspection tool and automated crawler. It captures packaging images, extracts text and measurements using computer vision, verifies compliance against statutory rules using deterministic Python code, and drafts official Show-Cause Notices with tamper-evident cryptographic proof.

---

## Core Architectural Philosophy

> *"Computer Vision and AI observe physical facts from packaging; a deterministic software engine interprets the law."*

### The Core Boundary Rule
* *AI & Computer Vision only read and measure:* They extract text strings, bounding boxes, and image pixel dimensions into structured data.
* *Deterministic Code enforces the law:* Python logic evaluates whether the extracted data satisfies the Legal Metrology Rules.
* *No Generative Hallucination:* LLMs (such as ChatGPT) are never used to decide legal guilt or compliance. The legal rule engine is 100% reproducible and testable.

---

## High-Level Architecture

The system is built as six decoupled layers:

### 1. Ingestion Layer
* *Physical Mode:* Dual-camera capture flow on mobile (Front Panel + Back Information Panel).
* *E-Commerce Mode (Rule 6(10)):* Headless web crawler (Playwright) auditing product listings on Blinkit, Zepto, Amazon, and Flipkart.

### 2. Perception & Computer Vision Layer
* *Dot-Matrix Image Dilation:* OpenCV filters that connect broken ink dots on expiry and MRP stamps before OCR.
* *Text Extraction:* PaddleOCR (DBNet detection + SVTR recognition) extracting English and Hindi text.
* *Metric Calibration:* Calculates real-world millimetres per pixel using the GS1 EAN-13 barcode as a physical reference ruler.

### 3. Normalized Evidence Layer (Data Contract)
* Converts all raw OCR text and bounding boxes into a typed, validated Pydantic data structure called NormalizedEvidence.

### 4. Human-in-the-Loop (HITL) Review Gate
* Automatically detects low-confidence OCR readings on critical fields (such as MRP or Net Quantity) and prompts the officer to review and confirm before legal evaluation.

### 5. Deterministic Legal Rule Engine
* Evaluates statutory requirements:
  * *Rule 6:* Mandatory declarations presence check.
  * *Rule 9:* Principal Display Panel (PDP) area vs. minimum font height in millimetres.
  * *Rule 13:* Correct statutory unit symbols (permits g, kg, ml, l, N; flags illegal gm, gms, ltr).
  * *Rule 5 / 6(1)(da):* Unit Sale Price (USP) formula calculation and 2-decimal rounding check.

### 6. Enforcement, Vault & Notice Drafting Layer
* *Compounding Engine:* Looks up civil compounding fine brackets under the *Jan Vishwas Act, 2023* based on repeat offence history.
* *Tamper-Evident Evidence Vault:* Seals the inspection metadata, GPS, and image hashes in an append-only SHA-256 hash chain ledger.
* *Notice Generator:* Automatically renders a complete Statutory Show-Cause Notice Draft PDF with visual evidence crops.

---

## Technology Stack

| Layer | Selected Technologies | Purpose |
| :--- | :--- | :--- |
| *Mobile & Field UI* | React 18, Next.js (PWA), TypeScript, TailwindCSS | Cross-platform web app that works on any Android/iOS phone or tablet without app store installation. |
| *Offline Storage* | IndexedDB (via Dexie.js), TanStack Query | Stores inspection records and image blobs locally on device when working in areas with no internet. |
| *Image Preprocessing* | OpenCV (opencv-python-headless), NumPy, Pillow | Glare removal, contrast enhancement (CLAHE), and dot-matrix inkjet character dilation. |
| *OCR & Text Recognition* | PaddleOCR v2.7 (DBNet + SVTR), ONNX Runtime | High-speed, multilingual (English + Devanagari) text polygon detection and recognition. |
| *Barcode Engine* | PyZbar, zxing-cpp | Fast EAN-13 barcode decoding to determine physical scale calibration (mm/pixel). |
| *Legal Rule Engine* | Python 3.11+, Pydantic v2, decimal.Decimal | Strict, deterministic statutory rule evaluation with exact arithmetic. |
| *E-Commerce Crawler* | Playwright (Python Async), BeautifulSoup4 | Scrapes dynamic product display pages under PCR Rule 6(10). |
| *Backend API* | FastAPI, Uvicorn, Pydantic v2 | High-throughput asynchronous REST API for cloud sync and processing. |
| *Primary Database* | PostgreSQL 16 + PostGIS extension | Secure relational storage for inspection sessions, geo-locations, and audit logs. |
| *Evidence Ledger* | SHA-256 Append-Only Hash Chain | Digital signature and tamper-evident chaining complying with Section 63 BSA 2023. |
| *PDF Notice Generator* | ReportLab, WeasyPrint, Jinja2 Templates | Generates formal, printable Show-Cause Notice Draft PDFs with embedded image crops. |

---

## Step-by-Step Inspection Pipeline

### Step 1: Packaging Session & Multi-Panel Ingestion
Because declarations are spread across different sides of a package (front, back, sides), the app groups captures into a single stateful *Inspection Session*:
* *Panel 1 (Front PDP):* Product identity, brand, and Net Quantity.
* *Panel 2 (Back Information Panel):* MRP, USP, Date of Manufacture/Packing, Batch Number, Manufacturer Address, Consumer Care.
* *Panel 3 (Side / Base - Optional):* Barcode, FSSAI number, veg/non-veg symbol.

### Step 2: Dot-Matrix Preprocessing & OCR
* *The Problem:* Variable manufacturing details (MRP, batch, dates) are printed on factory lines using dot-matrix inkjet printers. Standard OCR fails because the letters are made of separated dots.
* *The Solution:* OpenCV applies morphological dilation with an elliptical structuring kernel to expand the dots so they bridge together into solid characters before OCR detection.
* *Spatial Grouping:* A proximity parser pairs label keys with their values (e.g. associating the label MRP Rs. with 150.00).

### Step 3: Metric Physical Calibration (Pixels to Millimetres)
* Under Rule 9, text must meet minimum height thresholds (e.g. 2.5 mm).
* A standard GS1 EAN-13 barcode has a known nominal width of *37.29 mm*.
* *Formula:*
  `Resolution Factor (R_metric) = 37.29 mm / Barcode_Width_in_Pixels`
* *Font Height:*
  `Physical Font Height (mm) = Font_Height_in_Pixels × R_metric`
* *Fallback:* If no barcode exists, the officer places a standard reference card (85.60 mm × 53.98 mm) in the frame.

### Step 4: The NormalizedEvidence Data Contract
All extracted vision facts are converted into a standardized Python Pydantic model:

```python
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class VisualProof(BaseModel):
    source_panel: str           # "FRONT_PDP" or "BACK_INFO_PANEL"
    image_sha256: str           # Cryptographic hash of original image
    bounding_box: List[List[float]] # Bounding polygon [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
    raw_ocr_text: str           # Text exactly as read by OCR
    ocr_confidence: float       # Confidence score (0.0 to 1.0)

class NormalizedEvidenceItem(BaseModel):
    evidence_id: str
    field_type: str             # e.g., "mrp", "net_quantity", "unit_sale_price"
    raw_value: str
    numeric_value: Optional[float] = None
    statutory_unit: Optional[str] = None
    visual_proof: VisualProof
    measured_font_height_mm: Optional[float] = None
    is_officer_overridden: bool = False
    officer_override_value: Optional[str] = None
```

### Step 5: Risk-Tiered Confidence & Human Verification
To prevent false harassment of honest businesses:
* Critical fields (MRP, Net Quantity) require high OCR confidence (≥ 92% to 95%).
* If confidence falls below threshold, the mobile UI presents a verification dialog showing the cropped photo directly next to the extracted text.
* Any officer edit is recorded in an immutable audit log (raw_value, modified_value, officer_id, timestamp, reason).

### Step 6: Deterministic Statutory Rule Engine

#### 1. Unit Sale Price (USP) Verification (Rule 6(1)(da))
* *Formula:* `Calculated USP = MRP (in ₹) / Quantity (in Statutory Base Unit)`
* *Base Unit Rules:*
  * Packages < 1 kg: Base unit is *per gram (₹/g)* or *per 100g (₹/100g)*.
  * Packages ≥ 1 kg: Base unit is *per kilogram (₹/kg)*.
  * Packages < 1 L: Base unit is *per millilitre (₹/ml)* or *per 100ml*.
  * Packages ≥ 1 L: Base unit is *per litre (₹/L)*.
  * Items sold by count: Base unit is *per piece (₹/N)*.
* *Rounding Rule:* Declared USP must match Calculated USP rounded to 2 decimal places (tolerance: ± 0.01).

#### 2. Minimum Font Size Table (Rule 9)

| Area of Principal Display Panel (A) | Minimum Font Height (Normal) | Minimum Font Height (Blown/Moulded) |
| :--- | :--- | :--- |
| *A ≤ 50 sq cm* | 1.0 mm | 1.5 mm |
| *50 sq cm < A ≤ 100 sq cm* | 1.5 mm | 2.0 mm |
| *100 sq cm < A ≤ 500 sq cm* | 2.5 mm | 4.0 mm |
| *500 sq cm < A ≤ 2500 sq cm* | 4.0 mm | 6.0 mm |
| *A > 2500 sq cm* | 6.0 mm | 6.0 mm |

#### 3. Statutory Unit Symbol Syntax (Rule 13)
* *Permitted:* g, kg, ml, l, m, cm, sq_m, N
* *Prohibited Violations:* gm, gms, g., kg., KG, Kgs, ML, ltr, kilos

### Step 7: Decoupled Adjudication & Jan Vishwas Act, 2023
The *Jan Vishwas Act, 2023* amended Section 36 of the Legal Metrology Act, replacing criminal prosecution with civil compounding fines:

| Offence Category | Statutory Provision | Compounding Fee Schedule |
| :--- | :--- | :--- |
| *Non-Declaration / Erroneous Declaration* | Section 36(1) | 1st Offence: ₹25,000<br>2nd Offence: ₹50,000<br>Subsequent: Up to ₹1,00,000 |
| *Short-Weight / Quantity Discrepancy* | Section 36(2) | ₹10,000 to ₹50,000 (Adjudicated by Assistant Controller) |
| *E-Commerce Marketplace Non-Display* | Rule 6(10) r/w Section 29/36 | Compounding fee on Marketplace / Seller |

### Step 8: Tamper-Evident Evidence Vault (Hash Chaining)
To ensure electronic evidence is legally defensible under *Section 63 of Bharatiya Sakshya Adhiniyam, 2023 (BSA)*:
1. Every panel image and OCR result is hashed using SHA-256.
2. Every inspection block is cryptographically linked to the previous block:  
   `Block_Hash_n = SHA256(SessionData + ImageHashes + OfficerID + Timestamp + GPS + Block_Hash_{n-1})`
3. If anyone modifies a database row later, the hash chain breaks, providing instant proof of tampering.

### Step 9: Show-Cause Notice Draft PDF
The system automatically compiles a ready-to-issue *Statutory Inspection Finding & Show-Cause Notice Draft PDF* containing:
* Inspection date, time, GPS coordinates, officer ID, and merchant details.
* High-resolution cropped image plates showing the violation.
* Specific rule violated with statutory explanation.
* Verifiable QR code linking to the evidence vault.
* Signature block for the inspecting officer and merchant.

---

## Offline-First Synchronization Protocol

Field inspections frequently take place in rural warehouses with zero cellular reception.

1. *Local Capture:* Officer captures panels offline; app saves images and inspection data to *IndexedDB*.
2. *Idempotency Key:* App generates a time-ordered *UUIDv7* unique key on the device.
3. *Local Evaluation:* Rule engine runs locally and generates the draft memo offline.
4. *Auto-Sync:* When 4G/Wi-Fi reconnects, background sync queue sends the payload with the idempotency key header.
5. *Deduplication:* Server checks the key; if already received, it confirms without creating duplicate records.
6. *Cloud Confirmation:* Server writes to PostgreSQL, seals the hash ledger, and returns a verified sync status.

---

## Database Schema (PostgreSQL)

| Table Name | Primary Key | Relationships | Purpose |
| :--- | :--- | :--- | :--- |
| *INSPECTION_SESSION* | session_id (UUID) | Root parent | Stores officer ID, GPS coordinates, shop name, GSTIN, and overall inspection status. |
| *PACKAGING_PANEL* | panel_id (UUID) | FK → session_id | Stores panel images (front/back), image hashes, and metric calibration scale. |
| *NORMALIZED_EVIDENCE*| evidence_id (UUID) | FK → panel_id | Stores extracted declaration values, bounding boxes, units, and confidence scores. |
| *RULE_EVALUATION* | evaluation_id (UUID)| FK → session_id | Stores per-rule evaluation results (COMPLIANT, VIOLATION, INCONCLUSIVE). |
| *VIOLATION_FINDING* | violation_id (UUID) | FK → evaluation_id | Stores specific offence codes, legal severity, and cropped evidence image hashes. |
| *PENALTY_RULE* | offence_code (String)| Standalone registry | Master table of compounding penalty fee amounts under the Jan Vishwas Act. |
| *EVIDENCE_LEDGER* | block_id (UUID) | FK → session_id | Append-only SHA-256 blockchain-style hash ledger recording block height and hashes. |
| *OFFICER_AUDIT_LOG* | log_id (UUID) | FK → session_id | Immutable log recording any officer edits, reasons, and timestamps. |

---

## Multi-Channel Symmetry: Physical Retail vs. E-Commerce

Under *Rule 6(10) of the Packaged Commodities Rules*, e-commerce marketplaces (Amazon, Blinkit, Zepto, Flipkart) must display mandatory declarations on their digital product pages.

Instead of building two different systems, PRAMANA uses a single unified rule engine:
* *Physical Channel:* Mobile Camera → OpenCV → PaddleOCR → NormalizedEvidence
* *E-Commerce Channel:* Playwright Web Crawler → HTML Parser → NormalizedEvidence
* *Both channels feed into the exact same Python Legal Rule Engine.*

---

## Phased Implementation Roadmap for SIH 2026

### Tier 1: Core MVP (Hackathon Minimum Viable Product)
* Dual-panel camera capture flow (Front PDP + Back Panel).
* OpenCV preprocessing and PaddleOCR text extraction.
* GS1 barcode calibration engine (mm/pixel).
* Core Legal Rules: Rule 6 (Mandatory Declarations), Rule 13 (Units), Rule 5 (USP Math & Rounding).
* Officer review and override modal.
* Automated Show-Cause Notice Draft PDF generator.
* Local offline storage using IndexedDB.

### Tier 2: Winning Differentiators
* Dot-matrix inkjet dilation preprocessor (recovering faded batch/MRP stamps).
* E-Commerce Rule 6(10) URL crawler for Blinkit/Amazon.
* Cryptographic SHA-256 hash chain evidence ledger.
* Rule 9 font height vs. PDP area verification.
* Idempotent offline-to-cloud synchronization.

### Tier 3: Production Extensions
* Multilingual OCR support (Devanagari / Hindi state mandates).
* Jan Vishwas Act historical recidivism tracking matrix.
* Administrative analytics dashboard with risk index sorting.
* Public QR code verification portal.

---

## Jury Defense FAQ (Key Questions & Technical Answers)

### Q1: Why not use GPT-4 Vision or Gemini directly to inspect packages?
* *Answer:* Generative AI is non-deterministic and can hallucinate legal outcomes. It cannot measure sub-millimetre physical font heights and cannot run offline on an officer's phone in a warehouse. We use AI strictly for perception, while versioned Python code enforces the law.

### Q2: Does this app replace the Legal Metrology Officer?
* *Answer:* No. Legally, only an authorized officer has statutory authority to issue notices. The app acts as an investigative assistant, generating a *Show-Cause Notice Draft* that the officer reviews, confirms, and formally signs.

### Q3: How is evidence tamper-proofing ensured in court?
* *Answer:* Under Section 63 of Bharatiya Sakshya Adhiniyam, 2023 (BSA), the system generates an append-only SHA-256 hash chain sealing the raw image hashes, officer ID, UTC timestamp, GPS location, and findings. Altering any database entry breaks the chain.

### Q4: How do you measure font size on curved bottles or crumpled bags?
* *Answer:* The geometry engine performs quadrangle homography analysis. If perspective skew exceeds 15° or curvature is detected, the system sets geometric_confidence = LOW and prompts the officer to verify with a physical gauge, preventing false font-size violations.

### Q5: What if the OCR misreads ₹180 as ₹130?
* *Answer:* Critical fields enforce a strict confidence threshold (≥ 92%). Low-confidence reads require officer verification. Additionally, the system checks cross-field math: if USP × Net Qty ≠ MRP, an inconsistency flag is raised immediately.

### Q6: How does the system handle offline operation in remote areas?
* *Answer:* The app uses a local-first Progressive Web App (PWA) architecture with IndexedDB storage. Inspections are saved and evaluated offline. When network connectivity is restored, the sync queue uploads records using unique UUIDv7 idempotency keys to prevent duplicate entries.

---

## Conclusion

PRAMANA provides a robust, legally defensible, and technically sound architecture. By isolating probabilistic AI perception from deterministic legal enforcement, the system empowers enforcement officers, protects consumer rights, and scales compliance auditing across both physical retail and quick-commerce marketplaces in India.
