"""
ClauseWise - Subtask 4: Clause Summarization Module
"""

from .summarizer import summarize_clause, summarize_all_clauses
from .config import MODEL_PROVIDER, MODEL_NAME, PROMPT_TEMPLATE
from .utils import clean_text, truncate_text, is_valid_clause
from .evaluate import evaluate_summaries

__all__ = [
    "summarize_clause",
    "summarize_all_clauses",
    "clean_text",
    "truncate_text",
    "is_valid_clause",
    "evaluate_summaries",
    "MODEL_PROVIDER",
    "MODEL_NAME",
    "PROMPT_TEMPLATE",
]
