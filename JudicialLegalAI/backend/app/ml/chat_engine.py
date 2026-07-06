"""
RAG-based Legal Chat Engine
"""

from app.ml.nlp_utils import classify_crime
from app.ml.ipc_extractor import predict_ipc_sections
from app.models.models import Case
from sqlalchemy.orm import Session

LEGAL_KNOWLEDGE = {
    "bail": "Bail is governed by CrPC Sections 436-439. Bailable offences allow bail as a right. Non-bailable offences require court discretion based on nature of offence, flight risk, and criminal antecedents.",
    "cognizable": "Cognizable offences (Schedule I CrPC) allow police to arrest without warrant. Examples: murder (302), robbery (392), rape (376). Non-cognizable offences require magistrate warrant.",
    "evidence": "Evidence Act 1872 governs admissibility. Confessions to police are inadmissible (S.25). Dying declarations are admissible (S.32). Digital evidence is admissible under S.65B.",
    "appeal": "Appeals from Sessions Court go to High Court. High Court appeals go to Supreme Court. Limitation: 90 days for High Court, 90 days for Supreme Court from judgment date.",
    "anticipatory bail": "Anticipatory bail under S.438 CrPC is granted before arrest. Court considers nature of accusation, antecedents, possibility of fleeing justice.",
}

def answer_query(question: str, db: Session, history: list = []) -> dict:
    question_lower = question.lower()
    retrieved_cases = []
    answer = ""
    citations = []

    # Check legal knowledge base
    for topic, info in LEGAL_KNOWLEDGE.items():
        if topic in question_lower:
            answer = f"**{topic.title()}**: {info}"
            break

    # Search relevant cases
    try:
        search_terms = _extract_search_terms(question)
        from sqlalchemy import or_
        cases = db.query(Case).filter(
            or_(
                Case.summary.ilike(f"%{search_terms}%"),
                Case.crime_type.ilike(f"%{search_terms}%"),
                Case.title.ilike(f"%{search_terms}%"),
            )
        ).limit(3).all()

        for c in cases:
            retrieved_cases.append({
                "case_id": c.case_id,
                "title": c.title,
                "verdict": c.verdict,
                "year": c.year,
                "relevance": "Matches query context"
            })
            citations.append(c.case_id)
    except Exception:
        pass

    # Generate contextual answer
    if not answer:
        ipc_preds = predict_ipc_sections(question)
        if ipc_preds:
            top_ipc = ipc_preds[0]
            answer = (
                f"Based on your query about '{question[:100]}', the most relevant legal provision appears to be "
                f"**{top_ipc['section']} - {top_ipc['title']}** (confidence: {top_ipc['confidence']}). "
                f"{top_ipc['reasoning']}"
            )
        else:
            answer = (
                f"Your query relates to: '{question[:100]}'. "
                f"Based on legal principles and Indian Penal Code, I recommend consulting the relevant sections. "
                f"Please refer to the retrieved cases below for precedent analysis."
            )

    if citations:
        answer += f"\n\n**Referenced Cases**: {', '.join(citations)}"

    answer += "\n\n*⚠️ This is an AI-generated legal advisory. Consult a qualified legal professional for definitive guidance.*"

    return {
        "answer": answer,
        "retrieved_cases": retrieved_cases,
        "citations": citations
    }

def _extract_search_terms(question: str) -> str:
    stop_words = {"what", "is", "the", "a", "an", "in", "of", "for", "how", "when", "where", "who", "does", "can", "tell", "me", "about"}
    words = [w for w in question.lower().split() if w not in stop_words and len(w) > 3]
    return " ".join(words[:3])
