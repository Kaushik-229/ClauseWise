# ner_extractor.py — Named Entity Recognition for Subtask 5
import re
from typing import Dict, List, Any

# Try loading spacy model, fallback gracefully if not available
try:
    import spacy
    try:
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        nlp = None
except ImportError:
    nlp = None


def extract_clause_entities(text: str) -> Dict[str, List[str]]:
    """
    Extracts key legal entities (parties, monetary amounts, dates/deadlines, governing laws)
    from clause text using spaCy NER + specialized legal regex patterns.
    """
    entities = {
        "parties": [],
        "dates": [],
        "amounts": [],
        "laws_or_jurisdictions": [],
    }

    if not text or len(text.strip()) == 0:
        return entities

    # 1. Regex Entity Extraction
    # Monetary amounts
    amount_matches = re.findall(
        r"(\$\s*[\d,]+(?:\.\d+)?|\b[\d,]+\s*(?:USD|EUR|GBP|Dollars)\b)", text, re.IGNORECASE
    )
    for amt in amount_matches:
        if amt not in entities["amounts"]:
            entities["amounts"].append(amt)

    # Dates & Time durations
    date_matches = re.findall(
        r"(\b\d{1,2}\s+(?:days?|months?|years?|weeks?)\b|\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}(?:,\s*\d{4})?\b)",
        text,
        re.IGNORECASE,
    )
    for dt in date_matches:
        if dt not in entities["dates"]:
            entities["dates"].append(dt)

    # Party keywords
    party_keywords = ["Client", "Vendor", "Contractor", "Company", "Disclosing Party", "Receiving Party", "Licensor", "Licensee", "Buyer", "Seller"]
    for pk in party_keywords:
        if re.search(r"\b" + re.escape(pk) + r"\b", text, re.IGNORECASE):
            if pk not in entities["parties"]:
                entities["parties"].append(pk)

    # Governing law / Jurisdiction
    jurisdiction_match = re.findall(
        r"\b(?:laws of|State of|court of|jurisdiction of)\s+([A-Z][a-zA-Z\s]+?)(?=[.,;]|\b\s+and\b)", text
    )
    for jur in jurisdiction_match:
        jur_clean = jur.strip()
        if jur_clean and len(jur_clean.split()) <= 4 and jur_clean not in entities["laws_or_jurisdictions"]:
            entities["laws_or_jurisdictions"].append(jur_clean)

    # 2. spaCy NER Integration (if available)
    if nlp is not None:
        try:
            doc = nlp(text)
            for ent in doc.ents:
                val = ent.text.strip()
                if ent.label_ in ("ORG", "PERSON") and val not in entities["parties"] and len(val) > 2:
                    # Ignore common generic words misclassified as orgs
                    if val.lower() not in ["section", "article", "exhibit", "schedule"]:
                        entities["parties"].append(val)
                elif ent.label_ in ("DATE", "TIME") and val not in entities["dates"]:
                    entities["dates"].append(val)
                elif ent.label_ in ("MONEY", "CARDINAL") and "$" in val and val not in entities["amounts"]:
                    entities["amounts"].append(val)
                elif ent.label_ == "GPE" and val not in entities["laws_or_jurisdictions"]:
                    entities["laws_or_jurisdictions"].append(val)
        except Exception:
            pass

    return entities
