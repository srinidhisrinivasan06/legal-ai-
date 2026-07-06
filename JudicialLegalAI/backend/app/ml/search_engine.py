"""Semantic search and similar case ranking helpers."""

from __future__ import annotations

import math
from typing import List, Optional, Sequence

import numpy as np

_model = None


def _get_model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer

            _model = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception:
            _model = None
    return _model


def _normalize(text: str) -> str:
    return " ".join((text or "").lower().split())


def _compose_case_text(case) -> str:
    ipc_sections = ", ".join(case.ipc_sections or [])
    parties = case.parties or {}
    if isinstance(parties, dict):
        parties_text = " ".join(str(value) for value in parties.values())
    else:
        parties_text = str(parties)
    return _normalize(
        f"{case.case_id} {case.title} {case.summary} {case.full_judgment or ''} {case.crime_type} {ipc_sections} {parties_text}"
    )


def _vectorize_text(text: str) -> np.ndarray:
    model = _get_model()
    if model:
        try:
            return np.array(model.encode([text[:1000]])[0], dtype=np.float32)
        except Exception:
            pass

    try:
        from sklearn.feature_extraction.text import TfidfVectorizer

        vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=256)
        matrix = vectorizer.fit_transform([text])
        return matrix.toarray()[0].astype(np.float32)
    except Exception:
        # Lightweight hash-style fallback
        vector = np.zeros(64, dtype=np.float32)
        tokens = text.split()
        for token in tokens:
            index = abs(hash(token)) % len(vector)
            vector[index] += 1.0
        norm = np.linalg.norm(vector)
        return vector / norm if norm else vector


def _cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float:
    left_vector = np.asarray(left, dtype=np.float32)
    right_vector = np.asarray(right, dtype=np.float32)
    denominator = (np.linalg.norm(left_vector) * np.linalg.norm(right_vector)) + 1e-9
    return float(np.dot(left_vector, right_vector) / denominator) if denominator else 0.0


def get_embedding(text: str) -> Optional[List[float]]:
    vector = _vectorize_text(text)
    return vector.tolist() if vector.size else None


def semantic_search(query: str, cases: list) -> List[dict]:
    query_vector = _vectorize_text(query)
    ranked_cases = []

    for case in cases:
        case_text = _compose_case_text(case)
        case_vector = np.array(case.embedding, dtype=np.float32) if getattr(case, "embedding", None) else _vectorize_text(case_text)
        score = _cosine_similarity(query_vector, case_vector)
        payload = _case_to_dict(case, score)
        payload["match_reason"] = _build_match_reason(query, case_text, case)
        ranked_cases.append(payload)

    ranked_cases.sort(key=lambda item: item.get("similarity_score", 0), reverse=True)
    return ranked_cases


def find_similar_cases(case, db) -> List[dict]:
    from app.models.models import Case

    query_text = _compose_case_text(case)
    query_vector = np.array(case.embedding, dtype=np.float32) if getattr(case, "embedding", None) else _vectorize_text(query_text)
    candidates = db.query(Case).filter(Case.case_id != case.case_id).limit(250).all()

    scored = []
    for candidate in candidates:
        candidate_text = _compose_case_text(candidate)
        candidate_vector = np.array(candidate.embedding, dtype=np.float32) if getattr(candidate, "embedding", None) else _vectorize_text(candidate_text)
        score = _cosine_similarity(query_vector, candidate_vector)
        payload = _case_to_dict(candidate, score)
        payload["match_reason"] = _build_match_reason(query_text, candidate_text, candidate)
        scored.append(payload)

    scored.sort(key=lambda item: item.get("similarity_score", 0), reverse=True)
    if scored:
        return scored[:8]

    fallback = [candidate for candidate in candidates if candidate.crime_type == case.crime_type][:8]
    return [_case_to_dict(candidate, 0.72) for candidate in fallback]


def suggest_search_terms(query: str, cases: list) -> List[dict]:
    normalized_query = _normalize(query)
    suggestions = []
    seen = set()

    for case in cases:
        candidate_values = [case.case_id, case.title, case.crime_type, case.jurisdiction]
        candidate_values.extend(case.ipc_sections or [])
        for value in candidate_values:
            if not value:
                continue
            normalized_value = _normalize(str(value))
            if normalized_query in normalized_value and normalized_value not in seen:
                seen.add(normalized_value)
                suggestions.append({
                    "value": str(value),
                    "label": str(value),
                    "category": _guess_category(str(value)),
                })

    if not suggestions:
        for case in cases[:10]:
            for value in [case.case_id, case.title, case.crime_type]:
                if value and value not in seen:
                    seen.add(value)
                    suggestions.append({"value": value, "label": value, "category": _guess_category(value)})

    return suggestions[:8]


def _guess_category(value: str) -> str:
    lowered = value.lower()
    if lowered.startswith("case-"):
        return "case"
    if lowered.startswith("ipc"):
        return "ipc"
    return "case"


def _build_match_reason(query: str, case_text: str, case) -> str:
    query_terms = [term for term in _normalize(query).split() if len(term) > 3][:4]
    matched = [term for term in query_terms if term in case_text]
    if matched:
        return f"Matched query terms {', '.join(matched)} against {case.case_id} and supporting legal narrative."
    return f"Ranked by semantic similarity with {case.crime_type.lower()} and IPC context."


def _case_to_dict(c, score: float = None) -> dict:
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
    if score is not None:
        data["similarity_score"] = round(float(score), 3)
    return data
