# pipeline.py — ClauseWise End-to-End Pipeline Orchestrator
import os
import sys
import logging
from typing import List, Dict, Any

# Ensure project root directory is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Subtask 1 & 2 Imports
from Extraction.extraction import extract
from Extraction.clause_segmentation import segment_clauses

# Subtask 3 Import
from ClauseClassification.Models.predict import predict_clause

# Subtask 4 Imports (Summarization)
from summarization.summarizer import summarize_all_clauses

# Subtask 5 Imports (Risk & Effect Analysis)
from risk_analysis.risk_analyzer import analyze_risk_all_clauses

logger = logging.getLogger(__name__)


def process_document(file_path: str) -> List[Dict[str, Any]]:
    """
    End-to-End Pipeline connecting Subtasks 1 through 5:
    1. Extract Text from PDF/DOCX (Subtask 1)
    2. Segment Clauses using spaCy + Regex (Subtask 2)
    3. Classify Clauses & Assign Labels (Subtask 3)
    4. Summarize Clauses in Simple English (Subtask 4)
    5. Risk-Effect Analysis & Entity Extraction (Subtask 5)

    Returns: Enriched list of clause dictionaries ready for Subtask 6 Streamlit UI.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    # Subtask 1: Text Extraction (PDF / DOCX)
    logger.info(f"Subtask 1: Extracting text from {file_path}...")
    blocks = extract(file_path)

    # Subtask 2: Clause Segmentation
    logger.info(f"Subtask 2: Segmenting text blocks into clauses...")
    clauses = segment_clauses(blocks)

    # Convert Clause objects to list of standardized dictionaries
    clause_dicts = []
    for c in clauses:
        clause_dicts.append({
            "clause_id": getattr(c, "id", len(clause_dicts) + 1),
            "header": getattr(c, "header", None),
            "text": getattr(c, "text", ""),
            "start_para": getattr(c, "start_para", 0),
            "end_para": getattr(c, "end_para", 0),
            "sentences": getattr(c, "sentences", []),
        })

    # Subtask 3: Clause Classification
    logger.info("Subtask 3: Classifying clauses...")
    for item in clause_dicts:
        preds, _ = predict_clause(item["text"])
        if preds:
            item["label"] = preds[0]["label"]
            item["confidence"] = round(preds[0]["probability"], 4)
        else:
            item["label"] = "General"
            item["confidence"] = 0.50

    # Subtask 4: Clause Summarization
    logger.info("Subtask 4: Generating plain-English summaries...")
    clause_dicts = summarize_all_clauses(clause_dicts)

    # Subtask 5: Risk & Effect Analysis + NER
    logger.info("Subtask 5: Performing Risk-Effect analysis and NER extraction...")
    clause_dicts = analyze_risk_all_clauses(clause_dicts)

    logger.info(f"Pipeline complete. Processed {len(clause_dicts)} clauses.")
    return clause_dicts


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="ClauseWise Pipeline Runner")
    parser.add_argument("file_path", nargs="?", help="Path to contract PDF or DOCX file")
    args = parser.parse_args()

    if args.file_path:
        results = process_document(args.file_path)
        print(f"\nSuccessfully processed {len(results)} clauses from {args.file_path}")
        for r in results[:3]:
            print("\n--- Clause Sample ---")
            print(f"ID: {r['clause_id']} | Label: {r['label']} | Risk: {r['risk_level']}")
            print(f"Text: {r['text'][:100]}...")
            print(f"Summary: {r['summary']}")
            print(f"Effect: {r['effect']}")
    else:
        print("ClauseWise Pipeline Orchestrator loaded successfully.")
