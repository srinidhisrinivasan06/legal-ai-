"""
PDF Processing Pipeline:
1. Extract text (PyMuPDF + pdfplumber + OCR fallback)
2. NLP entity extraction
3. IPC section prediction
4. AI explanation generation
"""

import re
from typing import Optional
from app.ml.ipc_extractor import predict_ipc_sections
from app.ml.nlp_utils import extract_entities, classify_crime, assess_severity

def extract_text_from_pdf(pdf_path: str) -> str:
    text = ""

    # Try PyMuPDF first
    try:
        import fitz
        doc = fitz.open(pdf_path)
        for page in doc:
            text += page.get_text()
        doc.close()
        if len(text.strip()) > 100:
            return text
    except Exception:
        pass

    # Fallback to pdfplumber
    try:
        import pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n"
        if len(text.strip()) > 100:
            return text
    except Exception:
        pass

    # OCR fallback for scanned PDFs
    try:
        import fitz
        import pytesseract
        from PIL import Image
        import io
        doc = fitz.open(pdf_path)
        for page in doc:
            pix = page.get_pixmap(dpi=200)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            text += pytesseract.image_to_string(img) + "\n"
        doc.close()
    except Exception:
        pass

    return text

def process_pdf(pdf_path: str) -> dict:
    raw_text = extract_text_from_pdf(pdf_path)
    if not raw_text.strip():
        return {
            "case_summary": "Could not extract text from PDF",
            "crime_classification": "Unknown",
            "severity": "Unknown",
            "named_entities": {},
            "ipc_sections": [],
            "full_text_preview": ""
        }

    # Clean text
    clean_text = re.sub(r'\s+', ' ', raw_text).strip()

    entities = extract_entities(clean_text)
    crime_type = classify_crime(clean_text)
    severity = assess_severity(clean_text)
    ipc_sections = predict_ipc_sections(clean_text)
    summary = _generate_summary(clean_text, crime_type)

    return {
        "case_summary": summary,
        "crime_classification": crime_type,
        "severity": severity,
        "named_entities": entities,
        "ipc_sections": ipc_sections,
        "full_text_preview": clean_text[:2000]
    }

def _generate_summary(text: str, crime_type: str) -> str:
    sentences = [s.strip() for s in text.split('.') if len(s.strip()) > 40]
    key_sentences = sentences[:3]
    summary = ". ".join(key_sentences)
    if summary:
        return summary[:600] + "..."
    return f"Legal document related to {crime_type} case. Further analysis required."
