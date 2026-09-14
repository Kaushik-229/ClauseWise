# risk_analyzer.py — Fine-Grained Risk Scoring & Dynamic Analysis Engine for Subtask 5
import re
from typing import List, Dict, Any, Union
from .config import CATEGORY_BASE_RISK, HIGH_RISK_KEYWORDS, MEDIUM_RISK_KEYWORDS
from .ner_extractor import extract_clause_entities


def evaluate_clause_risk(text: str, label: str = "General", summary: str = "", entities: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Evaluates clause risk score (0-100 fine-grained), risk tag, detailed rationale,
    practical effect, and actionable recommendation dynamically.
    """
    if entities is None:
        entities = extract_clause_entities(text)

    text_lower = text.lower()
    label_clean = (label or "General").strip()

    # 1. Fine-grained Base Score Mapping (0-100 scale)
    base_scores = {
        "Uncapped Liability": 95,
        "Indemnification": 85,
        "Liquidated Damages": 80,
        "Non-Compete": 75,
        "Cap On Liability": 70,
        "Termination For Convenience": 65,
        "Ip Ownership Assignment": 65,
        "Exclusivity": 60,
        "No-Solicit Of Employees": 60,
        "Termination": 55,
        "Governing Law": 50,
        "Confidentiality": 45,
        "Payment Terms": 40,
        "Audit Rights": 40,
        "Warranty Duration": 35,
        "Insurance": 35,
        "Anti-Assignment": 30,
        "Renewal Term": 30,
        "Effective Date": 15,
        "Expiration Date": 15,
        "Notices": 10,
        "Definitions": 10,
    }

    risk_score = base_scores.get(label_clean, 50)
    triggered_high = []
    triggered_medium = []

    # 2. Check Keyword Triggers & Nuanced Modifiers
    for kw in HIGH_RISK_KEYWORDS:
        if kw in text_lower:
            triggered_high.append(kw)
            risk_score += 10

    for kw in MEDIUM_RISK_KEYWORDS:
        if kw in text_lower:
            triggered_medium.append(kw)
            risk_score += 4

    # 3. Fine-Grained Factor Adjustments
    is_uncapped = "unlimited" in text_lower or "uncapped" in text_lower or "without limitation" in text_lower
    if is_uncapped:
        risk_score += 15

    is_unilateral = ("contractor shall" in text_lower or "vendor shall" in text_lower) and not ("mutual" in text_lower or "each party shall" in text_lower)
    if is_unilateral:
        risk_score += 12

    # Check Days Threshold
    days_matches = [int(d) for d in re.findall(r"\b(\d+)\s*days?\b", text_lower)]
    if days_matches:
        min_days = min(days_matches)
        if min_days <= 14 and ("terminat" in text_lower or "cancel" in text_lower):
            risk_score += 15
        elif min_days <= 30 and ("terminat" in text_lower or "cancel" in text_lower):
            risk_score += 8

    # Monetary Amount Factor
    if entities.get("amounts"):
        risk_score += 10

    # Jurisdiction Factor
    if entities.get("laws_or_jurisdictions"):
        risk_score += 5

    # Clamp Score between 5 and 99
    risk_score = min(99, max(5, risk_score))

    # Determine Final Risk Level Badge
    if risk_score >= 70:
        final_level = "High"
    elif risk_score >= 40:
        final_level = "Medium"
    else:
        final_level = "Low"

    # 4. Generate Specific Risk Rationale
    risk_analysis = _generate_fine_grained_rationale(
        label_clean, final_level, risk_score, triggered_high, is_uncapped, is_unilateral, days_matches, entities
    )

    # 5. Generate Practical Effect
    effect = _generate_practical_effect(
        label_clean, final_level, text_lower, is_uncapped, is_unilateral, entities
    )

    # 6. Generate Actionable Recommendation
    recommendation = _generate_actionable_recommendation(
        label_clean, final_level, is_uncapped, is_unilateral, days_matches
    )

    return {
        "risk_level": final_level,
        "risk_score": risk_score,
        "risk_analysis": risk_analysis,
        "effect": effect,
        "recommendation": recommendation,
    }


def analyze_risk_all_clauses(clauses: List[Union[Dict[str, Any], Any]]) -> List[Union[Dict[str, Any], Any]]:
    """
    Batch entry point for Subtask 5.
    Enriches each clause with 'entities', 'risk_level', 'risk_score', 'risk_analysis',
    'effect', and 'recommendation'.
    """
    for clause in clauses:
        if isinstance(clause, dict):
            text = clause.get("text", "")
            label = clause.get("label", clause.get("header", "General"))
            summary = clause.get("summary", "")

            entities = extract_clause_entities(text)
            risk_info = evaluate_clause_risk(text, label, summary, entities)

            clause["entities"] = entities
            clause["risk_level"] = risk_info["risk_level"]
            clause["risk_score"] = risk_info["risk_score"]
            clause["risk_analysis"] = risk_info["risk_analysis"]
            clause["effect"] = risk_info["effect"]
            clause["recommendation"] = risk_info["recommendation"]

        elif hasattr(clause, "text"):
            text = getattr(clause, "text", "")
            label = getattr(clause, "label", getattr(clause, "header", "General"))
            summary = getattr(clause, "summary", "")

            entities = extract_clause_entities(text)
            risk_info = evaluate_clause_risk(text, label, summary, entities)

            setattr(clause, "entities", entities)
            setattr(clause, "risk_level", risk_info["risk_level"])
            setattr(clause, "risk_score", risk_info["risk_score"])
            setattr(clause, "risk_analysis", risk_info["risk_analysis"])
            setattr(clause, "effect", risk_info["effect"])
            setattr(clause, "recommendation", risk_info["recommendation"])

    return clauses


def _generate_fine_grained_rationale(
    label: str, risk_level: str, risk_score: int, triggered_high: list,
    is_uncapped: bool, is_unilateral: bool, days_matches: list, entities: dict
) -> str:
    """Synthesizes a fine-grained, quantitative risk rationale."""
    factors = []

    if is_uncapped:
        factors.append("Uncapped financial liability exposure without aggregate limit")
    if is_unilateral:
        factors.append("Unilateral performance obligation lacking reciprocal protection")
    if triggered_high:
        factors.append(f"High-exposure phrasing ({', '.join(['\"' + k + '\"' for k in triggered_high])})")
    if days_matches and min(days_matches) <= 30:
        factors.append(f"Short operational notice timeframe ({min(days_matches)} days)")
    if entities.get("amounts"):
        factors.append(f"Monetary commitment ({', '.join(entities['amounts'])})")
    if entities.get("laws_or_jurisdictions"):
        factors.append(f"Jurisdiction under {', '.join(entities['laws_or_jurisdictions'])}")

    if not factors:
        factors.append(f"Standard contractual provisions for {label}")

    return f"[{risk_level} Risk Tag — Score: {risk_score}/100] Evaluated based on: " + "; ".join(factors) + "."


def _generate_practical_effect(
    label: str, risk_level: str, text_lower: str, is_uncapped: bool, is_unilateral: bool, entities: dict
) -> str:
    """Generates dynamic practical legal and commercial effects for involved parties."""
    parties_str = "the performing party"
    if entities.get("parties"):
        parties_str = " and ".join(entities["parties"])

    amounts_str = f" involving monetary exposure of {', '.join(entities['amounts'])}" if entities.get("amounts") else ""

    if "indemnif" in text_lower or "hold harmless" in text_lower:
        scope = "unilateral" if is_unilateral else "mutual"
        cap = "without an aggregate financial cap" if is_uncapped else "subject to contract limits"
        return f"Legal Defense & Indemnity Effect: Creates a {scope} obligation requiring {parties_str} to pay all third-party legal claims, damages, and defense attorneys' fees{amounts_str} {cap}."

    elif "limitation of liability" in text_lower or "cap on liability" in text_lower:
        return f"Liability Limitation Effect: Sets a hard financial ceiling on recoverable damages{amounts_str}, barring claims for lost profits or indirect losses if a contract breach occurs."

    elif "terminat" in text_lower or "cancel" in text_lower:
        dates_str = f" with notice period of {', '.join(entities['dates'])}" if entities.get("dates") else ""
        return f"Contract Exit Effect: Grants cancellation rights{dates_str}, which could abruptly stop ongoing operations or revenue if exercised."

    elif "confidential" in text_lower or "non-disclosure" in text_lower:
        return f"Secrecy & Compliance Effect: Obligates strict non-disclosure of proprietary trade secrets and technical data, creating breach exposure if unauthorized disclosure occurs."

    elif "governing law" in text_lower or "jurisdiction" in text_lower:
        jur = f" of {', '.join(entities['laws_or_jurisdictions'])}" if entities.get("laws_or_jurisdictions") else ""
        return f"Litigation & Forum Effect: Mandates that all lawsuit proceedings take place under the law{jur}, requiring out-of-state legal representation."

    elif "non-compete" in text_lower or "compete" in text_lower:
        return f"Commercial Restriction Effect: Prevents {parties_str} from offering competing services or working with direct industry competitors."

    elif "intellectual property" in text_lower or "assign" in text_lower:
        return f"IP Ownership Transfer Effect: Permanently assigns all patents, code, designs, and work products created under the contract to the Client."

    elif "payment" in text_lower or "fee" in text_lower:
        return f"Financial Cash Flow Effect: Mandates strict invoice payment timelines{amounts_str} with potential interest penalties for late payments."

    return f"Practical Impact: Imposes binding legal obligations for {label} affecting {parties_str}."


def _generate_actionable_recommendation(
    label: str, risk_level: str, is_uncapped: bool, is_unilateral: bool, days_matches: list
) -> str:
    """Provides actionable negotiation advice tailored to the exact risk triggers found."""
    steps = []
    if is_uncapped:
        steps.append("Negotiate adding a monetary liability cap (e.g. equal to 1x-2x annual contract fees).")
    if is_unilateral:
        steps.append("Request making indemnification mutual so both parties receive equal protection.")
    if days_matches and min(days_matches) < 30:
        steps.append(f"Extend the notice period from {min(days_matches)} days to at least 30 business days.")

    if steps:
        return f"Actionable Advice ({risk_level} Risk): " + " ".join(steps)

    if risk_level == "High":
        return f"Actionable Advice (High Risk): Consult legal counsel to restrict the scope of {label} and insert specific monetary caps."
    elif risk_level == "Medium":
        return f"Actionable Advice (Medium Risk): Verify operational feasibility and ensure compliance timelines under {label} are realistic."
    else:
        return f"Actionable Advice (Low Risk): Standard commercial terms. Confirm alignment with operational scope."
