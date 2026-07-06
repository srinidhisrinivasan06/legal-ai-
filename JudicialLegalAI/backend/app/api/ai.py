from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.models import Case
from app.schemas.schemas import AIInsightRequest, AIInsightResponse
from app.ml.ai_engine import generate_insights, summarize_text
from app.ml.chat_engine import answer_query

router = APIRouter()

@router.post("/insights", response_model=AIInsightResponse)
def get_insights(req: AIInsightRequest, db: Session = Depends(get_db)):
    text = req.text
    if req.case_id:
        case = db.query(Case).filter(Case.case_id == req.case_id).first()
        if not case:
            raise HTTPException(status_code=404, detail="Case not found")
        text = case.full_judgment or case.summary
    if not text:
        raise HTTPException(status_code=400, detail="Provide case_id or text")
    return generate_insights(text)

@router.post("/summarize")
def summarize(req: AIInsightRequest, db: Session = Depends(get_db)):
    text = req.text
    if req.case_id:
        case = db.query(Case).filter(Case.case_id == req.case_id).first()
        if not case:
            raise HTTPException(status_code=404, detail="Case not found")
        text = case.full_judgment or case.summary
    if not text:
        raise HTTPException(status_code=400, detail="Provide case_id or text")
    return {"summary": summarize_text(text)}

@router.post("/chat")
def chat(payload: dict, db: Session = Depends(get_db)):
    question = payload.get("question", "")
    history = payload.get("history", [])
    if not question:
        raise HTTPException(status_code=400, detail="Question required")
    result = answer_query(question, db, history)
    return result
