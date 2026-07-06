"""
AI Engine: Generates insights, summaries, sentencing advisory
"""

from app.ml.ipc_extractor import predict_ipc_sections
from app.ml.nlp_utils import classify_crime, assess_severity

AGGRAVATING_PATTERNS = {
    "Premeditated act": ["planned", "premeditated", "cold blooded", "deliberate"],
    "Use of deadly weapon": ["knife", "gun", "firearm", "weapon", "sharp object"],
    "Prior criminal record": ["previous conviction", "habitual offender", "prior record", "repeat offender"],
    "Vulnerable victim": ["minor", "child", "elderly", "woman", "disabled"],
    "Multiple victims": ["multiple victims", "several persons", "mass", "group attack"],
    "Financial motive": ["for money", "monetary gain", "financial benefit", "greed"],
    "Gang activity": ["gang", "organized crime", "syndicate", "group conspiracy"],
}

MITIGATING_PATTERNS = {
    "First-time offender": ["first offence", "no prior record", "first time", "clean record"],
    "Provocation": ["provoked", "sudden provocation", "grave provocation", "heated argument"],
    "Cooperation with investigation": ["cooperated", "surrendered", "confessed", "admitted guilt"],
    "Juvenile offender": ["juvenile", "minor accused", "young age", "youth"],
    "Mental health issues": ["mental illness", "psychiatric", "insanity", "unsound mind"],
    "Remorse shown": ["remorse", "repentant", "apologized", "regret"],
    "Family circumstances": ["sole breadwinner", "dependent family", "poor background"],
}

SENTENCING_GUIDELINES = {
    "Murder": "Life imprisonment or death penalty (IPC 302). Court considers aggravating vs mitigating factors.",
    "Theft": "Imprisonment up to 3 years + fine (IPC 379). Enhanced if repeat offender.",
    "Fraud": "Imprisonment up to 7 years + fine (IPC 420). PMLA provisions may apply.",
    "Assault": "Imprisonment up to 1 year + fine (IPC 323). Grievous hurt: up to 7 years.",
    "Rape": "Minimum 10 years, may extend to life (IPC 376). Stricter post-2013 amendment.",
    "Robbery": "Minimum 10 years rigorous imprisonment (IPC 392).",
    "Kidnapping": "Imprisonment up to 7 years + fine (IPC 363).",
    "Cybercrime": "Varies under IT Act 2000/2008: 3-7 years imprisonment.",
    "Dowry": "Imprisonment up to 3 years + fine (IPC 498A).",
    "General Criminal Offense": "Sentence depends on specific IPC section and judicial discretion.",
}

def generate_insights(text: str) -> dict:
    crime_type = classify_crime(text)
    severity = assess_severity(text)
    ipc_sections = predict_ipc_sections(text)

    aggravating = _detect_factors(text, AGGRAVATING_PATTERNS)
    mitigating = _detect_factors(text, MITIGATING_PATTERNS)

    summary = _generate_case_summary(text, crime_type, severity)
    sentencing = SENTENCING_GUIDELINES.get(crime_type, SENTENCING_GUIDELINES["General Criminal Offense"])

    reasoning = (
        f"Based on analysis of the legal text, this case involves {crime_type} with {severity.lower()} severity. "
        f"The following IPC sections are applicable: {', '.join([s['section'] for s in ipc_sections[:3]])}. "
        f"{'Aggravating factors include: ' + ', '.join(aggravating[:2]) + '.' if aggravating else 'No significant aggravating factors detected.'} "
        f"{'Mitigating factors include: ' + ', '.join(mitigating[:2]) + '.' if mitigating else 'No mitigating factors detected.'} "
        f"NOTE: This is an AI-generated advisory. Final judgment rests entirely with the presiding judge."
    )

    return {
        "summary": summary,
        "recommended_ipc": ipc_sections[:5],
        "aggravating_factors": aggravating,
        "mitigating_factors": mitigating,
        "sentencing_advisory": f"[ADVISORY ONLY] {sentencing}",
        "reasoning": reasoning
    }

def summarize_text(text: str) -> str:
    sentences = [s.strip() for s in text.replace('\n', ' ').split('.') if len(s.strip()) > 50]
    if len(sentences) <= 4:
        return '. '.join(sentences)

    # Score sentences by legal keyword frequency
    legal_keywords = ["court", "accused", "verdict", "judgment", "held", "found guilty",
                     "acquitted", "convicted", "sentence", "appeal", "evidence", "complainant"]
    scored = []
    for i, sent in enumerate(sentences[:50]):
        score = sum(1 for kw in legal_keywords if kw.lower() in sent.lower())
        score += 2 if i < 5 else 0  # Boost early sentences
        scored.append((score, i, sent))

    top = sorted(scored, reverse=True)[:5]
    top_sorted = sorted(top, key=lambda x: x[1])  # Restore original order
    return '. '.join([t[2] for t in top_sorted]) + '.'

def _detect_factors(text: str, patterns: dict) -> list:
    text_lower = text.lower()
    detected = []
    for factor, keywords in patterns.items():
        if any(kw in text_lower for kw in keywords):
            detected.append(factor)
    return detected

def _generate_case_summary(text: str, crime_type: str, severity: str) -> str:
    sentences = [s.strip() for s in text.split('.') if len(s.strip()) > 60]
    intro = sentences[0] if sentences else "Legal case document"
    return (
        f"Case involves {crime_type} ({severity} severity). "
        f"{intro[:300]}. "
        f"AI analysis detected relevant legal provisions and patterns in the submitted document."
    )
