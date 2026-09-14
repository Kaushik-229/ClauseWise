# utils.py — Preprocessing Helpers for Subtask 4
import re

HEADER_PREFIX_PATTERN = re.compile(
    r'^\s*(?:(?:ARTICLE|SECTION)\s+[IVXLCDM\d\.\-:]+[:.\-]?\s*)?(?:[A-Z0-9\.\-\)]+\s+)?[A-Z\s,&\/\-]{3,60}(?:\.|\:|\s+[-–—]\s+|\s{2,})',
    re.IGNORECASE
)

SECTION_NUM_PATTERN = re.compile(r'^\s*(\d+(\.\d+)*)[\.\)]\s+')


def clean_text(text: str) -> str:
    """Strip extra whitespace, normalize quotes, remove page artifacts."""
    if not text:
        return ""
    text = " ".join(text.split())
    # Normalize fancy quotes
    text = text.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    return text.strip()


def extract_clause_body(text: str) -> str:
    """
    Strips leading section numbers and title headers (e.g. 'ARTICLE 1. INDEMNIFICATION')
    to ensure summarization operates on actual clause body content.
    """
    cleaned = clean_text(text)
    if not cleaned:
        return ""

    # Check if text starts with explicit section title header
    # e.g., "ARTICLE 1. INDEMNIFICATION AND LIABILITY The Contractor shall..."
    # or "SECTION 4.2 TERMINATION Either party may..."
    match = re.match(r'^\s*(?:ARTICLE|SECTION)\s+[IVXLCDM\d\.\-:]+[\.\:]?\s*(?:[A-Z\s,&\/\-]{3,60})?[\.\:]?\s*(.*)', cleaned, re.IGNORECASE)
    if match and len(match.group(1).strip()) > 10:
        return match.group(1).strip()

    # Check for simple numeric header e.g. "1.1 Indemnification. The Vendor..."
    match_num = re.match(r'^\s*\d+(\.\d+)*[\.\)]\s+(?:[A-Z][a-zA-Z\s]{2,40}[\.\:]\s+)?(.*)', cleaned)
    if match_num and len(match_num.group(2).strip()) > 10:
        return match_num.group(2).strip()

    # Check for ALL CAPS heading prefix ending in period or colon
    match_caps = re.match(r'^\s*([A-Z][A-Z\s,&\/\-]{3,50}[\.\:])\s*(.*)', cleaned)
    if match_caps and len(match_caps.group(2).strip()) > 10:
        return match_caps.group(2).strip()

    return cleaned


def truncate_text(text: str, max_tokens: int = 512) -> str:
    """Truncate overly long clauses to avoid token limit errors."""
    if not text:
        return ""
    words = text.split()
    if len(words) > max_tokens:
        return " ".join(words[:max_tokens])
    return text


def is_valid_clause(text: str) -> bool:
    """Skip empty or trivially short clauses (e.g. section headers only)."""
    if not text:
        return False
    body = extract_clause_body(text)
    return len(body.strip().split()) >= 4
