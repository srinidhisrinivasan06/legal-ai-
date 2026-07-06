from fastapi import APIRouter, UploadFile, File, HTTPException
from app.ml.pdf_processor import process_pdf
from app.schemas.schemas import PDFAnalysisResult
import tempfile, os

router = APIRouter()

@router.post("/upload-pdf", response_model=PDFAnalysisResult)
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files accepted")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        result = process_pdf(tmp_path)
        result["filename"] = file.filename
        result["status"] = "analyzed"
        return result
    finally:
        os.unlink(tmp_path)

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    return {"filename": file.filename, "status": "received", "size": file.size}
