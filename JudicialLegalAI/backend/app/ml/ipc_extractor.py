"""
IPC Section Prediction Engine
Hybrid: Rule-based keyword matching + TF-IDF similarity scoring
"""

import re
from typing import List
from app.ml.ipc_data import IPC_SECTIONS

def predict_ipc_sections(text: str) -> List[dict]:
    text_lower = text.lower()
    results = []

    for section_id, info in IPC_SECTIONS.items():
        matched_keywords = []
        evidence_snippets = []

        for keyword in info["keywords"]:
            if keyword.lower() in text_lower:
                matched_keywords.append(keyword)
                # Find evidence snippet
                idx = text_lower.find(keyword.lower())
                start = max(0, idx - 60)
                end = min(len(text), idx + len(keyword) + 100)
                snippet = text[start:end].strip()
                evidence_snippets.append(f'..."{ snippet}"...')

        if matched_keywords:
            confidence = min(0.95, 0.45 + (len(matched_keywords) * 0.12))
            confidence = round(confidence, 2)

            results.append({
                "section": section_id,
                "title": info["title"],
                "confidence": confidence,
                "reasoning": _build_reasoning(section_id, info["title"], matched_keywords, text),
                "evidence_snippet": evidence_snippets[0] if evidence_snippets else "Detected in document context"
            })

    # Sort by confidence descending
    results.sort(key=lambda x: x["confidence"], reverse=True)

    # If no rule-based match, use TF-IDF fallback
    if not results:
        results = _tfidf_fallback(text)

    return results[:8]  # Return top 8

def _build_reasoning(section: str, title: str, keywords: List[str], text: str) -> str:
    crime_context = _extract_crime_context(text)
    kw_str = ", ".join(f'"{k}"' for k in keywords[:3])
    return (
        f"{section} ({title}) applies because the document contains indicators: {kw_str}. "
        f"The narrative context suggests {crime_context}. "
        f"This section covers {title.lower()} which matches the detected pattern in the legal text."
    )

def _extract_crime_context(text: str) -> str:
    lower = text.lower()
    if any(w in lower for w in ["murder", "killed", "death", "deceased"]):
        return "a violent crime resulting in death"
    if any(w in lower for w in ["stole", "theft", "taken without consent"]):
        return "unauthorized taking of property"
    if any(w in lower for w in ["fraud", "cheating", "deceived"]):
        return "financial fraud or deception"
    if any(w in lower for w in ["assault", "hurt", "beaten"]):
        return "physical assault or bodily harm"
    if any(w in lower for w in ["rape", "sexual assault"]):
        return "sexual violence"
    return "criminal activity as described in the document"

def _tfidf_fallback(text: str) -> List[dict]:
    """TF-IDF based fallback when no keyword matches"""
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        import numpy as np

        section_texts = [f"{k} {v['title']} {' '.join(v['keywords'])}"
                        for k, v in IPC_SECTIONS.items()]
        section_ids = list(IPC_SECTIONS.keys())

        vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=500)
        corpus = section_texts + [text[:1000]]
        tfidf = vectorizer.fit_transform(corpus)

        query_vec = tfidf[-1]
        section_vecs = tfidf[:-1]
        scores = cosine_similarity(query_vec, section_vecs)[0]

        top_idx = np.argsort(scores)[::-1][:3]
        results = []
        for i in top_idx:
            if scores[i] > 0.05:
                sec_id = section_ids[i]
                info = IPC_SECTIONS[sec_id]
                results.append({
                    "section": sec_id,
                    "title": info["title"],
                    "confidence": round(float(scores[i]) * 0.6, 2),
                    "reasoning": f"TF-IDF semantic similarity suggests {sec_id} ({info['title']}) may be applicable based on document content patterns.",
                    "evidence_snippet": "Detected via semantic text analysis"
                })
        return results
    except Exception:
        return []
