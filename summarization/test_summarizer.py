# test_summarizer.py — Unit Tests for Subtask 4
import unittest
from summarization.summarizer import summarize_clause, summarize_all_clauses
from summarization.utils import clean_text, is_valid_clause, truncate_text
from summarization.evaluate import evaluate_summaries


class TestSummarizer(unittest.TestCase):

    def test_clean_text(self):
        dirty = "  The   Contractor  shall\n\t indemnifying...  "
        self.assertEqual(clean_text(dirty), "The Contractor shall indemnifying...")

    def test_is_valid_clause(self):
        self.assertFalse(is_valid_clause(""))
        self.assertFalse(is_valid_clause("1. ARTICLE I"))
        self.assertTrue(is_valid_clause("This is a valid legal clause with enough words."))

    def test_truncate_text(self):
        long_text = "word " * 100
        truncated = truncate_text(long_text, max_tokens=10)
        self.assertEqual(len(truncated.split()), 10)

    def test_summarize_clause_basic(self):
        text = "The Vendor shall indemnify and hold harmless the Client from all third party claims."
        result = summarize_clause(text, "Indemnification")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)
        self.assertNotIn("N/A", result)

    def test_summarize_clause_empty(self):
        result = summarize_clause("", "Indemnification")
        self.assertEqual(result, "N/A — clause too short to summarize.")

    def test_batch_summarization(self):
        clauses = [
            {"clause_id": "c1", "text": "Either party may terminate this agreement upon 30 days written notice.", "label": "Termination"},
            {"clause_id": "c2", "text": "Short", "label": "Header"}
        ]
        result = summarize_all_clauses(clauses)
        self.assertEqual(len(result), 2)
        self.assertIn("summary", result[0])
        self.assertIn("summary", result[1])

    def test_evaluate_summaries(self):
        preds = ["Client will pay vendor $500.", "Agreement ends in 30 days."]
        refs = ["Client agrees to pay vendor $500.", "Termination requires 30 days notice."]
        metrics = evaluate_summaries(preds, refs)
        self.assertIn("rouge1", metrics)
        self.assertGreaterEqual(metrics["rouge1"], 0.0)


if __name__ == "__main__":
    unittest.main()
