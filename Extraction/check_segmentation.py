from extraction import extract
from clause_segmentation import segment_clauses

blocks = extract("data/synthetic/contract_0.docx")
clauses = segment_clauses(blocks)
for c in clauses:
    print(f"[{c.id}] {c.header}")
    print("  ", c.text[:100])