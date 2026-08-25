# PRAMANA: Perception & Legal Engine

This directory contains the core intelligence of PRAMANA: the computer vision pipeline for reading text from packages and the deterministic legal rule engine for evaluating statutory requirements.

## Technology Stack
- **Image Preprocessing**: OpenCV (opencv-python-headless), NumPy, Pillow
- **OCR Engine**: PaddleOCR v2.7 (DBNet + SVTR), ONNX Runtime
- **Barcode Decoding**: PyZbar, zxing-cpp
- **Rule Engine**: Python 3.11+, Pydantic v2, `decimal.Decimal`
- **Notice Generation**: ReportLab, WeasyPrint, Jinja2 Templates

*(Source code to be initialized)*
