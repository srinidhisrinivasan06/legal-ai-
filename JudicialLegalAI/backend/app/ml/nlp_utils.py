"""
NLP Utilities: Entity extraction, crime classification, severity assessment
"""

import re
from typing import Dict

CRIME_KEYWORDS = {
    "Murder": ["murder", "homicide", "killed", "deceased", "shot dead", "strangled"],
    "Theft": ["theft", "stole", "stolen", "pickpocket", "shoplifting", "burglary"],
    "Fraud": ["fraud", "cheating", "deception", "forgery", "misrepresentation", "ponzi"],
    "Assault": ["assault", "hurt", "beaten", "attacked", "punched", "grievous hurt"],
    "Rape": ["rape", "sexual assault", "ravished", "sexual violence"],
    "Robbery": ["robbery", "dacoity", "armed robbery", "loot", "snatched"],
    "Kidnapping": ["kidnapping", "abduction", "kidnapped", "abducted"],
    "Cybercrime": ["cybercrime", "hacking", "phishing", "online fraud", "data breach"],
    "Dowry": ["dowry", "dowry harassment", "matrimonial cruelty", "498a"],
    "Extortion": ["extortion", "blackmail", "threatened for money"],
    "Narcotics": ["drugs", "narcotic", "cocaine", "heroin", "ndps"],
    "Corruption": ["bribery", "corruption", "kickback", "illegal gratification"],
}

SEVERITY_INDICATORS = {
    "High": ["murder", "rape", "dacoity", "terrorism", "kidnapping", "acid attack", "death penalty"],
    "Medium": ["robbery", "assault", "fraud", "extortion", "forgery", "grievous hurt"],
    "Low": ["theft", "cheating", "insult", "wrongful restraint", "mischief"],
}

def extract_entities(text: str) -> Dict:
    entities = {
        "persons": [],
        "locations": [],
        "dates": [],
        "organizations": []
    }

    # Try spaCy if available
    try:
        import spacy
        try:
            nlp = spacy.load("en_core_web_sm")
        except Exception:
            nlp = None

        if nlp:
            doc = nlp(text[:5000])
            for ent in doc.ents:
                if ent.label_ == "PERSON" and ent.text not in entities["persons"]:
                    entities["persons"].append(ent.text)
                elif ent.label_ in ("GPE", "LOC") and ent.text not in entities["locations"]:
                    entities["locations"].append(ent.text)
                elif ent.label_ == "DATE" and ent.text not in entities["dates"]:
                    entities["dates"].append(ent.text)
                elif ent.label_ == "ORG" and ent.text not in entities["organizations"]:
                    entities["organizations"].append(ent.text)
            return {k: v[:10] for k, v in entities.items()}
    except Exception:
        pass

    # Regex fallback
    date_patterns = re.findall(
        r'\b(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4}|\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})\b',
        text, re.IGNORECASE
    )
    entities["dates"] = list(set(date_patterns))[:8]

    # Extract names after common legal prefixes
    name_pattern = re.findall(r'(?:accused|complainant|appellant|respondent|vs?\.?|petitioner)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})', text)
    entities["persons"] = list(set(name_pattern))[:8]

    return entities

def classify_crime(text: str) -> str:
    text_lower = text.lower()
    scores = {}
    for crime, keywords in CRIME_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        if score > 0:
            scores[crime] = score
    if scores:
        return max(scores, key=scores.get)
    return "General Criminal Offense"

def assess_severity(text: str) -> str:
    text_lower = text.lower()
    for level, keywords in SEVERITY_INDICATORS.items():
        if any(kw in text_lower for kw in keywords):
            return level
    return "Medium"
