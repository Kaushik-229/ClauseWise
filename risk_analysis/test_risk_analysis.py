# test_risk_analysis.py — Unit Tests for Subtask 5
import unittest
from risk_analysis.ner_extractor import extract_clause_entities
from risk_analysis.risk_analyzer import evaluate_clause_risk, analyze_risk_all_clauses


class TestRiskAnalysis(unittest.TestCase):

    def test_ner_extractor(self):
        text = "The Contractor shall pay $50,000 to the Client within 30 days under the laws of the State of Delaware."
        entities = extract_clause_entities(text)
        self.assertIn("Contractor", entities["parties"])
        self.assertIn("Client", entities["parties"])
        self.assertTrue(len(entities["amounts"]) > 0 or len(entities["dates"]) > 0)

    def test_evaluate_clause_risk_high(self):
        text = "The Vendor shall indemnify and hold harmless the Client with unlimited liability."
        risk_info = evaluate_clause_risk(text, "Indemnification")
        self.assertEqual(risk_info["risk_level"], "High")
        self.assertIn("High Risk", risk_info["risk_analysis"])
        self.assertIsNotNone(risk_info["effect"])

    def test_evaluate_clause_risk_low(self):
        text = "This section defines standard terms for notices sent via email."
        risk_info = evaluate_clause_risk(text, "Notices")
        self.assertEqual(risk_info["risk_level"], "Low")

    def test_batch_analyze_risk(self):
        clauses = [
            {
                "clause_id": 1,
                "text": "The Vendor agrees to indemnify Client for $100,000 within 15 days.",
                "label": "Indemnification",
                "summary": "Vendor must pay Client for losses."
            }
        ]
        result = analyze_risk_all_clauses(clauses)
        self.assertEqual(len(result), 1)
        self.assertIn("entities", result[0])
        self.assertIn("risk_level", result[0])
        self.assertIn("effect", result[0])
        self.assertIn("risk_analysis", result[0])


if __name__ == "__main__":
    unittest.main()
