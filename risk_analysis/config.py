# config.py — Settings and Rules for Subtask 5 (Risk-Effect Analysis)

# Default risk levels by clause classification category
CATEGORY_BASE_RISK = {
    "Indemnification": "High",
    "Limitation of Liability": "High",
    "Liquidated Damages": "High",
    "Termination for Cause": "High",
    "Non-Compete": "High",
    "Warranty Disclaimer": "High",
    "Intellectual Property Rights": "Medium",
    "Confidentiality": "Medium",
    "Governing Law": "Medium",
    "Payment Terms": "Medium",
    "Termination": "Medium",
    "Definitions": "Low",
    "Notices": "Low",
    "Severability": "Low",
    "Miscellaneous": "Low",
}

# Key high-risk phrases that escalate clause risk
HIGH_RISK_KEYWORDS = [
    "unlimited liability",
    "sole discretion",
    "indemnify and hold harmless",
    "without limitation",
    "immediate termination",
    "irreparable harm",
    "waive any right",
    "punitive damages",
    "consequential damages",
    "liquidated damages",
    "personal liability",
]

MEDIUM_RISK_KEYWORDS = [
    "30 days written notice",
    "material breach",
    "confidential information",
    "exclusive jurisdiction",
    "interest rate",
    "penalty",
]
