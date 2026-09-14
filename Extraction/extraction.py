# extraction.py
import re, io
from dataclasses import dataclass
from typing import List
try:
    import pymupdf
except ImportError:
    try:
        import fitz as pymupdf
    except ImportError:
        pymupdf = None

try:
    import docx
except ImportError:
    docx = None

try:
    from PIL import Image
    import pytesseract
except ImportError:
    Image = None
    pytesseract = None

@dataclass
class TextBlock:
    text: str
    page: int            # 1-indexed; 0 for docx (no page concept)
    para_idx: int
    is_heading: bool = False
    style: str = ""

def extract_pdf(path: str, ocr_fallback: bool = True) -> List[TextBlock]:
    if pymupdf is None:
        raise ImportError("PyMuPDF (fitz) is required for PDF extraction. Run `pip install PyMuPDF`.")
    doc = pymupdf.open(path)
    blocks, para_idx = [], 0
    for page_num, page in enumerate(doc, start=1):
        raw = page.get_text("blocks")
        raw.sort(key=lambda b: (round(b[1], 1), round(b[0], 1)))  # reading order
        found_text = any(b[4].strip() for b in raw)

        if not found_text and ocr_fallback and pytesseract is not None and Image is not None:  # scanned page
            pix = page.get_pixmap(dpi=300)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            ocr_text = pytesseract.image_to_string(img).strip()
            if ocr_text:
                blocks.append(TextBlock(ocr_text, page_num, para_idx))
                para_idx += 1
            continue

        for b in raw:
            text = re.sub(r"\s+", " ", b[4].strip())
            if text:
                blocks.append(TextBlock(text, page_num, para_idx))
                para_idx += 1
    doc.close()
    return blocks

def extract_docx(path: str) -> List[TextBlock]:
    if docx is None:
        raise ImportError("python-docx is required for DOCX extraction. Run `pip install python-docx`.")
    d = docx.Document(path)
    blocks = []
    for i, para in enumerate(d.paragraphs):
        text = para.text.strip()
        if not text:
            continue
        style = para.style.name if para.style else ""
        blocks.append(TextBlock(text, 0, i, style.lower().startswith(("heading", "title")), style))
    for t_idx, table in enumerate(d.tables):        # contracts often define terms in tables
        for row in table.rows:
            row_text = " | ".join(c.text.strip() for c in row.cells if c.text.strip())
            if row_text:
                blocks.append(TextBlock(row_text, 0, 1_000_000 + t_idx, style="table"))
    return blocks

def extract(path: str) -> List[TextBlock]:
    if path.lower().endswith(".pdf"):
        return extract_pdf(path)
    if path.lower().endswith(".docx"):
        return extract_docx(path)
    raise ValueError(f"Unsupported file type: {path}")