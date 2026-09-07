# ClauseWise
 
**Legal Contract Summarizer with Clause-Level Impact Analysis**
 
ClauseWise is an NLP system that takes a legal contract (PDF/DOCX), breaks it down clause by clause, classifies each clause by type, summarizes it in plain English, and explains the potential risk or effect it has on the signing party — making dense legal documents accessible to non-experts.
 
---
 
## Problem Statement
 
Legal contracts are long, dense, and written in language most people can't easily parse. A single unfavorable clause — like an uncapped liability term or a one-sided termination condition — can have serious consequences, but it's easy to miss buried in pages of legal text. ClauseWise automates the first pass of contract review: identifying what each clause says, what it means in plain terms, and how risky it is.
 
---
 
## Features
 
- **Clause segmentation** — splits a raw contract into individual clauses
- **Clause classification** — tags each clause by type (indemnity, termination, liability, confidentiality, etc.)
- **Plain-English summarization** — condenses legal language into a 1–2 sentence summary
- **Risk/effect analysis** — flags each clause as favorable / neutral / unfavorable with a plain-language explanation
- **Entity extraction** — pulls out parties, dates, monetary values, and jurisdictions
- **Simple web UI** — view original clause, summary, and risk tag side by side
---
 
## Architecture
 
```
Contract (PDF/DOCX)
        │
        ▼
 Document Parser (PyMuPDF / docx2txt)
        │
        ▼
 Clause Segmentation (regex + spaCy)
        │
   ┌────┴─────┐
   ▼          ▼
Clause      NER Extraction
Classifier  (parties, dates,
(LegalBERT)  amounts)
   │            │
   ▼            ▼
Summarization  Risk/Effect Mapper
(T5/BART)      (rules + classifier)
   │            │
   └─────┬──────┘
         ▼
   Output UI (Streamlit/Gradio)
   original clause | summary | risk tag | explanation
```
 
The pipeline parses and segments the contract first, then runs classification and entity extraction in parallel on each clause. Their outputs feed into summarization and risk mapping respectively, and everything is merged into a single clause-level view.
 
---
 
## Tech Stack
 
| Component | Technology |
|---|---|
| Clause segmentation | spaCy, regex |
| Clause classification | LegalBERT / InLegalBERT (HuggingFace Transformers) |
| Summarization | T5 / BART |
| Risk/effect prediction | Rule-based templates + DistilBERT classifier |
| Entity extraction | spaCy / Legal-NER |
| Frontend | Streamlit / Gradio |
| Language | Python 3.10+ |
 
---
 
## Datasets
 
- [CUAD](https://www.atticusprojectai.org/cuad) — Contract Understanding Atticus Dataset (500+ contracts, 41 clause-type labels)
- [LEDGAR](https://metatext.io/datasets/ledgar) — large-scale labeled contract provisions
- BillSum / legal summarization corpora — for summarization training/evaluation
- Custom test set — curated NDAs, rental, and employment contracts for qualitative testing
---
 
## Project Structure
 
```
clausewise/
├── data/                  # raw and processed datasets
├── src/
│   ├── parsing/           # document parsing and clause segmentation
│   ├── classification/    # clause classifier (LegalBERT)
│   ├── summarization/     # summarization model (T5/BART)
│   ├── risk_mapping/      # rule templates + risk classifier
│   └── ner/                # entity extraction
├── app/                   # Streamlit/Gradio frontend
├── notebooks/             # experiments and evaluation
├── requirements.txt
└── README.md
```
 
---
 
## Installation
 
```bash
git clone https://github.com/<your-username>/clausewise.git
cd clausewise
pip install -r requirements.txt
```
 
---
 
## Usage
 
```bash
# Run the web app
streamlit run app/main.py
```
 
Upload a contract (PDF/DOCX) through the UI to get a clause-by-clause breakdown with summaries and risk tags.
 
---
 
## Evaluation
 
- **Classification**: Precision / Recall / F1 on CUAD test split
- **Summarization**: ROUGE-1/2/L against reference summaries
- **Risk prediction**: agreement with expert/LLM-labeled risk tags
- **Usability**: small user study on whether non-experts can spot risky clauses using the tool
---
 
## Roadmap
 
- [ ] Baseline clause classifier on CUAD
- [ ] Summarization fine-tuning
- [ ] Rule-based risk mapper (v1)
- [ ] Streamlit demo
- [ ] Learned risk classifier (v2)
- [ ] Multi-language contract support
---
