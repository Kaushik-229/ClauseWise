"""
ClauseWise - Subtask 5: Risk & Effect Analysis + NER Extraction Module
"""

from .risk_analyzer import evaluate_clause_risk, analyze_risk_all_clauses
from .ner_extractor import extract_clause_entities

__all__ = [
    "evaluate_clause_risk",
    "analyze_risk_all_clauses",
    "extract_clause_entities",
]
