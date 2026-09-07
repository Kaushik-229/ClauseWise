from extraction import extract

blocks = extract("data/synthetic/contract_0.docx")
for b in blocks[:10]:
    print(b.para_idx, "|", b.text[:80])