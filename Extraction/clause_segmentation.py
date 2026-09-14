import re
from dataclasses import dataclass, field
from typing import List, Optional
try:
    import spacy
    try:
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        nlp = None
except ImportError:
    nlp = None

def _split_sentences(text: str) -> List[str]:
    if nlp is not None:
        try:
            return [s.text.strip() for s in nlp(text).sents]
        except Exception:
            pass
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]

HEADER_PATTERNS = [
    re.compile(r'^\s*(\d+(\.\d+)*)[\.\)]\s+.+'),                 # 1.   1.1)   2.3.1.
    re.compile(r'^\s*\(([a-zA-Z]|[ivxlcdm]+)\)\s+.+', re.I),      # (a)  (iv)
    re.compile(r'^\s*(ARTICLE|SECTION)\s+[IVXLCDM\d]+[:.\-]?\s*.*', re.I),
]
ALLCAPS_HEADING = re.compile(r'^[A-Z][A-Z\s,&/\-]{3,60}$')

@dataclass
class Clause:
    id: int
    header: Optional[str]
    text: str
    start_para: int
    end_para: int
    sentences: List[str] = field(default_factory=list)

def is_header(line: str) -> bool:
    if any(p.match(line) for p in HEADER_PATTERNS):
        return True
    stripped = line.strip()
    return bool(ALLCAPS_HEADING.match(stripped) and len(stripped.split()) <= 8)

def segment_clauses(blocks) -> List[Clause]:
    clauses, current_lines, current_header, current_start = [], [], None, None
    clause_id = 0

    def flush(end_para):
        nonlocal current_lines, current_header, current_start, clause_id
        text = " ".join(current_lines).strip()
        if text:
            clause_id += 1
            clauses.append(Clause(
                id=clause_id, header=current_header, text=text,
                start_para=current_start, end_para=end_para,
                sentences=_split_sentences(text),
            ))
        current_lines, current_header = [], None

    for b in blocks:
        if is_header(b.text):
            flush(b.para_idx - 1)
            current_header, current_start, current_lines = b.text, b.para_idx, [b.text]
        else:
            current_start = current_start if current_start is not None else b.para_idx
            current_lines.append(b.text)

    flush(blocks[-1].para_idx if blocks else 0)
    return clauses if len(clauses) > 1 else _fallback_paragraph_split(blocks)

def _fallback_paragraph_split(blocks) -> List[Clause]:
    """No headers detected — treat each non-trivial paragraph as one clause."""
    clauses = []
    for i, b in enumerate(blocks, start=1):
        if len(b.text.split()) < 4:      # skip stray short lines
            continue
        clauses.append(Clause(
            id=i, header=None, text=b.text,
            start_para=b.para_idx, end_para=b.para_idx,
            sentences=[s.text.strip() for s in nlp(b.text).sents],
        ))
    return clauses