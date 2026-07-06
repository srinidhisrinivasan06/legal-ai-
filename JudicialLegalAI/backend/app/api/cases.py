from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
from app.core.database import get_db
from app.models.models import Case
from app.ml.search_engine import semantic_search, find_similar_cases, suggest_search_terms

router = APIRouter()

@router.get("/search")
def search_cases(
    q: Optional[str] = Query(None),
    crime_type: Optional[str] = None,
    year: Optional[int] = None,
    jurisdiction: Optional[str] = None,
    ipc_section: Optional[str] = None,
    verdict: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    query = db.query(Case)

    if q:
        query = query.filter(
            or_(
                Case.title.ilike(f"%{q}%"),
                Case.summary.ilike(f"%{q}%"),
                Case.case_id.ilike(f"%{q}%"),
                Case.crime_type.ilike(f"%{q}%"),
            )
        )
    if crime_type:
        query = query.filter(Case.crime_type.ilike(f"%{crime_type}%"))
    if year:
        query = query.filter(Case.year == year)
    if jurisdiction:
        query = query.filter(Case.jurisdiction.ilike(f"%{jurisdiction}%"))
    if ipc_section:
        query = query.filter(Case.ipc_sections.isnot(None))
        query = query.all()
        query = [case for case in query if ipc_section in (case.ipc_sections or [])]
        total = len(query)
        cases = query[(page - 1) * limit: page * limit]
        if q and len(cases) > 0:
            try:
                ranked = semantic_search(q, cases)
                return {"total": total, "page": page, "results": ranked}
            except Exception:
                pass

        return {
            "total": total,
            "page": page,
            "results": [_serialize(c) for c in cases]
        }
    if verdict:
        query = query.filter(Case.verdict.ilike(f"%{verdict}%"))

    total = query.count()
    cases = query.offset((page - 1) * limit).limit(limit).all()

    # Semantic re-ranking if query provided
    if q and len(cases) > 0:
        try:
            ranked = semantic_search(q, cases)
            return {"total": total, "page": page, "results": ranked}
        except Exception:
            pass

    return {
        "total": total,
        "page": page,
        "results": [_serialize(c) for c in cases]
    }


@router.get("/suggestions")
def search_suggestions(q: str = Query(..., min_length=2), db: Session = Depends(get_db)):
    cases = db.query(Case).limit(200).all()
    return {"query": q, "suggestions": suggest_search_terms(q, cases)}

@router.get("/similar/{case_id}")
def similar_cases(case_id: str, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    similar = find_similar_cases(case, db)
    return {"case_id": case_id, "similar_cases": similar}

@router.get("/{case_id}")
def get_case(case_id: str, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    payload = _serialize(case, full=True)
    payload["similar_cases"] = find_similar_cases(case, db)
    return payload

def _serialize(c: Case, full: bool = False):
    data = {
        "case_id": c.case_id,
        "title": c.title,
        "year": c.year,
        "jurisdiction": c.jurisdiction,
        "crime_type": c.crime_type,
        "ipc_sections": c.ipc_sections or [],
        "summary": c.summary,
        "verdict": c.verdict,
        "sentence": c.sentence,
        "parties": c.parties,
    }
    if full:
        data["full_judgment"] = c.full_judgment
        data["evidence"] = c.evidence
    return data
