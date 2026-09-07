# make_test_files.py
from docx import Document as DocxDocument
from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas
from textwrap import wrap

def write_docx(text, path):
    d = DocxDocument()
    for para in text.split("\n\n"):
        d.add_paragraph(para)
    d.save(path)

def write_pdf(text, path):
    c = canvas.Canvas(path, pagesize=LETTER)
    width, height = LETTER
    y = height - 50
    for line in text.split("\n"):
        for wrapped in (wrap(line, 90) or [""]):
            c.drawString(50, y, wrapped)
            y -= 14
            if y < 50:
                c.showPage()
                y = height - 50
    c.save()

import os, json

os.makedirs("data/synthetic", exist_ok=True)

for i in range(20):                      # convert a subset — 20 is enough to test
    with open(f"data/synthetic/contract_{i}.txt", encoding="utf-8") as f:
        text = f.read()
    write_docx(text, f"data/synthetic/contract_{i}.docx")
    write_pdf(text, f"data/synthetic/contract_{i}.pdf")

print("Done — wrote .docx and .pdf for 20 synthetic contracts")    