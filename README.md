<div align="center">
  <h1>PRAMANA</h1>
  <p><b>Evidence you can trust</b></p>
  <p><i>Automated Legal Metrology Inspection & Notice Drafting Engine</i></p>
  <p><b>SIH 2026 Problem Statement ID: 26034</b></p>
</div>

## 📌 Problem Statement
**Title:** Software System to check compliance of Packaged Commodities under Legal Metrology(Packaged Commodities) Rules, 2011 by scanning products, images and labels.

In India, every packaged commodity is legally required by the *Legal Metrology (Packaged Commodities) Rules, 2011* to display clear, accurate declarations (MRP, Net Quantity, Unit Sale Price, Dates, Manufacturer details, etc.).

Currently, government *Legal Metrology Officers (LMOs)* conduct physical retail inspections manually. This manual process is slow and cannot scale to inspect millions of retail goods and e-commerce listings.

## 🚀 Introducing PRAMANA
**PRAMANA** (Evidence you can trust) is a mobile-first inspection tool and automated crawler. It captures packaging images, extracts text and measurements using computer vision, verifies compliance against statutory rules using deterministic Python code, and drafts official Show-Cause Notices with tamper-evident cryptographic proof.

### 🧠 Core Philosophy
> *"Computer Vision and AI observe physical facts from packaging; a deterministic software engine interprets the law."*
- **AI & Computer Vision only read and measure.** No Generative Hallucination.
- **Deterministic Code enforces the law.**

## 🏗️ How It Works (Inspection Pipeline)
```mermaid
flowchart TD
    subgraph Ingestion
    A1[Physical Mobile Capture] --> B(Image Preprocessing & Dot-Matrix Dilation)
    A2[E-Commerce Crawler] --> B
    end

    subgraph Perception
    B --> C[PaddleOCR Text Extraction]
    B --> D[Barcode Metric Calibration]
    end
    
    subgraph Structuring
    C --> E[Normalized Evidence Data Contract]
    D --> E
    end
    
    subgraph Verification
    E --> F{Confidence Check}
    F -- Low Confidence --> G[Human-in-the-Loop Review]
    G --> H
    F -- High Confidence --> H[Deterministic Legal Rule Engine]
    end
    
    subgraph Enforcement
    H --> I[Check Jan Vishwas Act Compounding Engine]
    I --> J[Tamper-Evident SHA-256 Vault]
    J --> K[Generate Show-Cause Notice PDF]
    end
```

## 🛠️ Technology Stack
| Layer | Selected Technologies | Purpose |
| :--- | :--- | :--- |
| **Mobile & Field UI** | React 18, Next.js (PWA), TypeScript, TailwindCSS | Cross-platform web app (Android/iOS) |
| **Offline Storage** | IndexedDB (Dexie.js), TanStack Query | Stores inspection records offline |
| **Image Preprocessing**| OpenCV, NumPy, Pillow | Glare removal, dot-matrix inkjet dilation |
| **OCR** | PaddleOCR v2.7, ONNX Runtime | English + Devanagari text polygon detection |
| **Barcode Engine** | PyZbar, zxing-cpp | Physical scale calibration (mm/pixel) |
| **Legal Rule Engine** | Python 3.11+, Pydantic v2 | Deterministic statutory rule evaluation |
| **E-Commerce Crawler** | Playwright (Python Async), BeautifulSoup4 | Scrapes e-commerce listings |
| **Backend API** | FastAPI, PostgreSQL, PostGIS | High-throughput asynchronous REST API |
| **Evidence Ledger** | SHA-256 Append-Only Hash Chain | Digital signature and tamper-evident chaining |
| **PDF Notice Gen** | ReportLab, WeasyPrint, Jinja2 | Show-Cause Notice Draft PDFs |

## 📂 Repository Structure
- `/frontend`: Next.js PWA code for field officers.
- `/backend`: FastAPI server and PostgreSQL schema.
- `/ml-engine`: OpenCV pre-processors and PaddleOCR pipelines.
- `/crawler`: Playwright scripts for auditing Blinkit/Amazon listings.
- `architecture.md`: Detailed System Architecture Document (SAD).

## ⚡ Getting Started
*(Instructions for setting up the environment locally will be updated as the codebase grows)*
```bash
git clone https://github.com/your-username/PRAMANA.git
cd PRAMANA
```
