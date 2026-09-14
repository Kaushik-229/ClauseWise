# config.py — Centralized Settings for Subtask 4 (Clause Summarization)
import os

# Model settings
MODEL_PROVIDER = os.getenv("SUMMARIZER_PROVIDER", "auto")  # Options: "auto", "huggingface", "openai", "fallback"
MODEL_NAME = os.getenv("SUMMARIZER_MODEL", "t5-small")    # e.g., "t5-small", "facebook/bart-large-cnn", "gpt-4o-mini"
MAX_CLAUSE_TOKENS = 512  # Truncate clauses longer than this
MAX_SUMMARY_WORDS = 80   # Allow comprehensive plain-English summaries
RETRY_ATTEMPTS = 2       # Retry attempts on model API/generation errors

# User Requested Prompt Template
PROMPT_TEMPLATE = """You are a legal assistant explaining contract terms to a non-lawyer.
Explain the clause in simple language while making sure nothing is left out from the clause to a non law background person, also include each important name/ organization involved in the contract and their roles.

Clause Type: {label}
Clause Text: {clause_text}"""
