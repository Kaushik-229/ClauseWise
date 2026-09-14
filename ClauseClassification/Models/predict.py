import os
import json
import re
import logging

logger = logging.getLogger(__name__)

# ============================================================
# PATH RESOLUTION
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LABELS_PATH = os.path.join(BASE_DIR, "labels.json")

# ============================================================
# LOAD LABEL MAPPING
# ============================================================
label_names = []
if os.path.exists(LABELS_PATH):
    with open(LABELS_PATH, "r", encoding="utf-8") as f:
        label_names = json.load(f)

# ============================================================
# LOAD MODEL & TOKENIZER WITH FALLBACK
# ============================================================
tokenizer = None
model = None
device = "cpu"

try:
    import torch
    from transformers import AutoTokenizer, AutoModelForSequenceClassification

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if os.path.exists(os.path.join(BASE_DIR, "model.safetensors")) or os.path.exists(os.path.join(BASE_DIR, "pytorch_model.bin")):
        tokenizer = AutoTokenizer.from_pretrained(BASE_DIR)
        model = AutoModelForSequenceClassification.from_pretrained(BASE_DIR)
        model.eval()
        model.to(device)
except Exception as e:
    logger.warning(f"Could not load PyTorch transformer model: {e}. Falling back to enhanced rule classifier.")

# ============================================================
# PREDICTION FUNCTION
# ============================================================
def predict_clause(clause_text, threshold=0.3):
    """
    Classifies a single clause text into legal categories.
    Returns: (predictions_above_threshold, all_predictions)
    """
    if not clause_text or len(clause_text.strip()) == 0:
        return [{"label": "Miscellaneous", "probability": 1.0}], [{"label": "Miscellaneous", "probability": 1.0}]

    if model is not None and tokenizer is not None:
        try:
            inputs = tokenizer(
                clause_text,
                return_tensors="pt",
                truncation=True,
                max_length=256
            )
            inputs = {key: value.to(device) for key, value in inputs.items()}

            with torch.no_grad():
                outputs = model(**inputs)
                probabilities = torch.sigmoid(outputs.logits)[0]

            predictions = []
            predictionsP = []
            for i, probability in enumerate(probabilities):
                prob_val = probability.item()
                label_str = label_names[i] if i < len(label_names) else f"Label_{i}"
                item = {"label": label_str, "probability": prob_val}
                if prob_val >= threshold:
                    predictions.append(item)
                predictionsP.append(item)

            if not predictions and predictionsP:
                best = max(predictionsP, key=lambda x: x["probability"])
                predictions = [best]

            predictions.sort(key=lambda x: x["probability"], reverse=True)
            return predictions, predictionsP
        except Exception as e:
            logger.warning(f"Transformer inference error: {e}. Using fallback classifier.")

    # Enhanced Rule-Based Classifier
    return _rule_based_classify(clause_text, threshold)


def _rule_based_classify(clause_text, threshold=0.3):
    text_lower = clause_text.lower()

    # Rule definitions with weighted keyword patterns
    rules = {
        "Indemnification": [
            (r"\bindemnif\w*\b", 0.5), (r"\bhold harmless\b", 0.5), (r"\bdefend and hold\b", 0.4), (r"\bindemnity\b", 0.4)
        ],
        "Uncapped Liability": [
            (r"\bunlimited liability\b", 0.6), (r"\bwithout limitation of liability\b", 0.5), (r"\bshall not be limited\b", 0.5)
        ],
        "Cap On Liability": [
            (r"\blimitation of liability\b", 0.5), (r"\bcap on liability\b", 0.5), (r"\bshall not exceed\b", 0.4), (r"\baggregate liability\b", 0.4)
        ],
        "Termination For Convenience": [
            (r"\bterminate for convenience\b", 0.6), (r"\bterminate without cause\b", 0.6), (r"\bterminate at any time\b", 0.4)
        ],
        "Termination": [
            (r"\bterminat\w*\b", 0.4), (r"\bcancel\w*\b", 0.3), (r"\bexpiration\b", 0.3), (r"\bwritten notice of termination\b", 0.4)
        ],
        "Non-Compete": [
            (r"\bnon-compete\b", 0.6), (r"\bshall not compete\b", 0.6), (r"\brestrictive covenant\b", 0.3)
        ],
        "No-Solicit Of Employees": [
            (r"\bnon-solicit\b", 0.5), (r"\bsolicit any employee\b", 0.6), (r"\bhire or solicit\b", 0.5)
        ],
        "No-Solicit Of Customers": [
            (r"\bsolicit any customer\b", 0.6), (r"\bsolicit clients\b", 0.6)
        ],
        "Exclusivity": [
            (r"\bexclusiv\w*\b", 0.5), (r"\bsole supplier\b", 0.5), (r"\bexclusive right\b", 0.5)
        ],
        "Confidentiality": [
            (r"\bconfidential\w*\b", 0.5), (r"\bnon-disclosure\b", 0.5), (r"\bproprietary information\b", 0.4)
        ],
        "Governing Law": [
            (r"\bgoverning law\b", 0.6), (r"\bjurisdiction\b", 0.5), (r"\bchoice of law\b", 0.5), (r"\blaws of the state of\b", 0.5), (r"\bcourt of\b", 0.3)
        ],
        "Ip Ownership Assignment": [
            (r"\bintellectual property\b", 0.4), (r"\bassigns? all rights?\b", 0.5), (r"\bwork for hire\b", 0.5), (r"\bpatent\b", 0.3), (r"\bcopyright\b", 0.3)
        ],
        "License Grant": [
            (r"\bgrant\w* a license\b", 0.6), (r"\blicense grant\b", 0.6), (r"\broyalty-free license\b", 0.5)
        ],
        "Audit Rights": [
            (r"\baudit\b", 0.5), (r"\binspect books\b", 0.5), (r"\bexamine records\b", 0.4)
        ],
        "Insurance": [
            (r"\binsurance\b", 0.6), (r"\bcoverage\b", 0.3), (r"\bcommercial general liability\b", 0.5)
        ],
        "Liquidated Damages": [
            (r"\bliquidated damages\b", 0.6), (r"\bpre-agreed damages\b", 0.5)
        ],
        "Warranty Duration": [
            (r"\bwarranty\b", 0.5), (r"\bwarranties\b", 0.5), (r"\brepresent\w* and warrant\b", 0.4)
        ],
        "Anti-Assignment": [
            (r"\bassignment\b", 0.4), (r"\bshall not assign\b", 0.5), (r"\bneither party may assign\b", 0.5)
        ],
        "Parties": [
            (r"\bby and between\b", 0.5), (r"\bentered into by\b", 0.5), (r"\breferred to as\b", 0.3)
        ],
        "Effective Date": [
            (r"\beffective date\b", 0.6), (r"\beffective as of\b", 0.6)
        ],
        "Expiration Date": [
            (r"\bexpiration date\b", 0.6), (r"\bshall expire on\b", 0.6)
        ],
        "Renewal Term": [
            (r"\bauto-renew\b", 0.6), (r"\bautomatic renewal\b", 0.6), (r"\brenewal term\b", 0.5)
        ],
    }

    scored_results = []
    for label, patterns in rules.items():
        score = 0.0
        for pattern, weight in patterns:
            if re.search(pattern, text_lower):
                score += weight

        if score > 0:
            prob = min(0.98, round(score, 2))
            scored_results.append({"label": label, "probability": prob})

    scored_results.sort(key=lambda x: x["probability"], reverse=True)

    predictions = [item for item in scored_results if item["probability"] >= threshold]
    predictionsP = scored_results if scored_results else [{"label": "Miscellaneous", "probability": 0.5}]

    if not predictions:
        if scored_results:
            predictions = [scored_results[0]]
        else:
            predictions = [{"label": "Miscellaneous", "probability": 0.5}]

    return predictions, predictionsP


if __name__ == "__main__":
    clause = "The Vendor shall indemnify and hold harmless the Client from all third party claims."
    predictions, predictionsP = predict_clause(clause)
    print("Predicted Labels:", predictions)