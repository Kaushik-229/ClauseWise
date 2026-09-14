# test_pipeline.py — Integration Test for full ClauseWise workflow
import os
import json
import unittest
from Extraction.extraction import TextBlock
from Extraction.clause_segmentation import segment_clauses
from ClauseClassification.Models.predict import predict_clause
from summarization import summarize_all_clauses
from risk_analysis import analyze_risk_all_clauses
from pipeline import process_document


class TestEndToEndPipeline(unittest.TestCase):

    def test_end_to_end_flow(self):
        # 1. Simulate extracted TextBlocks from PDF/DOCX
        blocks = [
            TextBlock("ARTICLE 1. INDEMNIFICATION AND LIABILITY", 1, 0),
            TextBlock("The Contractor shall indemnify, defend, and hold harmless the Client, its officers, and employees against any and all liabilities, damages, claims, and expenses exceeding $500,000 arising within 60 days under the laws of the State of New York.", 1, 1),
            TextBlock("ARTICLE 2. CONFIDENTIALITY", 1, 2),
            TextBlock("Each party agrees to maintain in confidence all non-public information disclosed under this agreement for a period of 3 years.", 1, 3),
            TextBlock("ARTICLE 3. TERMINATION", 1, 4),
            TextBlock("Either party may terminate this agreement upon 30 days written notice to the other party.", 1, 5),
        ]

        # 2. Segment into clauses
        clauses = segment_clauses(blocks)
        self.assertGreaterEqual(len(clauses), 2)

        # 3. Format as dict list & Classify
        clause_dicts = []
        for c in clauses:
            preds, _ = predict_clause(c.text)
            label = preds[0]["label"] if preds else "General"
            clause_dicts.append({
                "clause_id": c.id,
                "header": c.header,
                "text": c.text,
                "label": label,
            })

        # 4. Summarize (Subtask 4)
        clause_dicts = summarize_all_clauses(clause_dicts)

        # 5. Risk-Effect Analysis (Subtask 5)
        clause_dicts = analyze_risk_all_clauses(clause_dicts)

        # Verification of outputs across all layers
        for item in clause_dicts:
            self.assertIn("summary", item)
            self.assertIn("risk_level", item)
            self.assertIn("risk_analysis", item)
            self.assertIn("effect", item)
            self.assertIn("entities", item)
            self.assertIn(item["risk_level"], ["High", "Medium", "Low"])

        print("\n--- Pipeline Data Sample Output ---")
        print(json.dumps(clause_dicts[0], indent=2))


if __name__ == "__main__":
    unittest.main()
