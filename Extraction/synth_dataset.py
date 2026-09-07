# synth_dataset.py
from datasets import load_dataset
import random

ledgar = load_dataset("coastalcph/lex_glue", "ledgar")["train"]
LABELS = ledgar.features["label"].names

def make_synthetic_contract(n_clauses=8, seed=None):
    rng = random.Random(seed)
    idxs = rng.sample(range(len(ledgar)), n_clauses)
    lines, ground_truth = [], []
    for i, idx in enumerate(idxs, start=1):
        row = ledgar[idx]
        header = f"{i}. {LABELS[row['label']].replace('_', ' ').title()}"
        lines += [header, row["text"]]
        ground_truth.append({"header": header, "text": row["text"], "label": LABELS[row["label"]]})
    return "\n\n".join(lines), ground_truth

contract_text, ground_truth = make_synthetic_contract(seed=42)