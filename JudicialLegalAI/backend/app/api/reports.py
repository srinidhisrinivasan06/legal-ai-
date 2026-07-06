from io import BytesIO

from fastapi import APIRouter, Body
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

router = APIRouter()


@router.post("/pdf")
def export_pdf(payload: dict = Body(...)):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    pdf.setTitle("Judicial AI Analysis Report")
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(48, height - 48, "Judicial AI Analysis Report")

    pdf.setFont("Helvetica", 10)
    y = height - 78

    def write_line(text: str):
        nonlocal y
        wrapped = _wrap_text(text, 95)
        for line in wrapped:
            if y < 72:
                pdf.showPage()
                pdf.setFont("Helvetica", 10)
                y = height - 48
            pdf.drawString(48, y, line)
            y -= 14

    for key, value in payload.items():
        write_line(f"{str(key).replace('_', ' ').title()}: {value}")

    pdf.showPage()
    pdf.save()
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="legal-analysis-report.pdf"'},
    )


def _wrap_text(text: str, width: int):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) > width and current:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines