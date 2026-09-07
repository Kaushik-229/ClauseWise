import json
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification


# ============================================================
# PATH
# ============================================================

MODEL_PATH = "."


# ============================================================
# LOAD LABEL MAPPING
# ============================================================

with open("labels.json", "r", encoding="utf-8") as f:
    label_names = json.load(f)

print("Number of labels:", len(label_names))


# ============================================================
# LOAD TOKENIZER
# ============================================================

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_PATH
)


# ============================================================
# LOAD TRAINED MODEL
# ============================================================

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_PATH
)

model.eval()


# ============================================================
# DEVICE
# ============================================================

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

model.to(device)

print("Using device:", device)


# ============================================================
# PREDICTION FUNCTION
# ============================================================

def predict_clause(clause_text, threshold=0.5):

    inputs = tokenizer(
        clause_text,
        return_tensors="pt",
        truncation=True,
        max_length=256
    )

    inputs = {
        key: value.to(device)
        for key, value in inputs.items()
    }

    with torch.no_grad():

        outputs = model(**inputs)

        probabilities = torch.sigmoid(
            outputs.logits
        )[0]


    predictions = []
    predictionsP = []

    for i, probability in enumerate(probabilities):

        probability = probability.item()

        if probability >= threshold:

            predictions.append({
                "label": label_names[i],
                "probability": probability
            })
        predictionsP.append({
                        "label": label_names[i],
                        "probability": probability
                    })


    return predictions, predictionsP


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    clause = """
    The Company Cannot have proper Details
    """

    predictions, predictionsP = predict_clause(clause)
    print(predictionsP)
    print("\nPredicted Labels:")

    if not predictions:

        print("No label exceeded the threshold.")

    else:

        for prediction in predictions:

            print(
                f"{prediction['label']}: "
                f"{prediction['probability']:.4f}"
            )