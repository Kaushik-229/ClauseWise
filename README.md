# ClauseWise

**Legal contract summarizer with clause-level risk analysis**

ClauseWise reads a PDF or DOCX contract, splits it into clauses, classifies each one, explains it in plain English and flags its risk. It is meant for a first pass over a contract and is not legal advice.

## Features

- PDF and DOCX parsing, with optional OCR for scanned PDF pages
- Clause segmentation using heading patterns, with a paragraph-level fallback
- Clause classification with a fine-tuned LegalBERT model (40 CUAD categories)
- Plain-English titles and summaries
- Rule-based risk score (0–100), High/Medium/Low tag, rationale, practical effect and recommendation
- Extraction of parties, dates, amounts and jurisdictions
- Streamlit UI with risk filter, text search, and PDF/CSV export

## Pipeline

```
PDF / DOCX
    │
Text extraction (PyMuPDF / python-docx)
    │
Clause segmentation (regex + spaCy)
    │
Classification (LegalBERT, keyword fallback)
    │
Summarization (T5 / OpenAI / template fallback)
    │
Entity extraction + rule-based risk scoring
    │
Streamlit UI → PDF / CSV report
```

## Setup

Requires Python 3.10+.

```bash
git clone https://github.com/Kaushik-229/ClauseWise.git
cd ClauseWise
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install streamlit pandas torch "transformers>=5,<6" spacy pymupdf python-docx reportlab
python -m spacy download en_core_web_sm
```

Optional packages: `pytesseract pillow` (OCR, also needs the Tesseract binary), `openai`, `rouge-score`.

### Model weights

The weights are too large for GitHub. Download `model.safetensors` from [Google Drive](https://drive.google.com/file/d/1Yi0H4JZ9FgtlnVaogxZXCP8Y7x0siITO/view?usp=sharing) (also on Hugging Face as `SSN134/clause_classifier_legalbert`) and place it in `ClauseClassification/Models/`.

**Without this file, the app silently uses a keyword-based classifier.**

## Usage

```bash
streamlit run app.py              # web app
python pipeline.py contract.pdf   # command line
```

## Summarization modes

Set `SUMMARIZER_PROVIDER` to choose:

| Value | Behaviour |
|---|---|
| `auto` (default) | Tries Hugging Face, then OpenAI, then templates |
| `huggingface` | Local model (`SUMMARIZER_MODEL`, default `t5-small`) |
| `openai` | OpenAI API (needs `OPENAI_API_KEY`) |
| `fallback` | Built-in templates, fully offline |

**Known limitation:** Transformers 5 removed the `summarization` pipeline, so the local T5 path does not currently run. `auto` moves on to OpenAI or the templates.

**Privacy:** if `openai` is installed and an API key is set, `auto` can send clause text to OpenAI.

## Project structure

```
ClauseWise/
├── app.py                  # Streamlit UI
├── pipeline.py             # End-to-end orchestration
├── pdf_generator.py        # PDF report
├── test_pipeline.py        # Integration test
├── Extraction/             # Parsing and segmentation
├── ClauseClassification/   # Training notebook, datasets, model files
├── summarization/          # Summaries and ROUGE evaluation
└── risk_analysis/          # Entity extraction and risk rules
```

## Testing

```bash
python -m unittest test_pipeline.py
```

## Dataset

[CUAD](https://www.atticusprojectai.org/cuad), the Contract Understanding Atticus Dataset.

## Limitations

- Risk scores are hand-written heuristics and have not been validated by legal experts.
- Template summaries can state things a clause does not say, so always check the original text.
- The app shows only the top predicted category per clause.

## Roadmap

- Restore and fine-tune local summarization
- Learned risk classifier
- `requirements.txt`
- Multi-language support

## License

MIT. See [LICENSE](LICENSE).
