# run_eval.py
import json
from difflib import SequenceMatcher
from extraction import extract
from clause_segmentation import segment_clauses

def score(predicted_texts, ground_truth_texts):
    matched = 0
    for gt in ground_truth_texts:
        best = max((SequenceMatcher(None, gt, p).ratio() for p in predicted_texts), default=0)
        if best > 0.8:
            matched += 1
    precision = matched / max(len(predicted_texts), 1)
    recall = matched / max(len(ground_truth_texts), 1)
    return precision, recall

precisions, recalls = [], []
for i in range(20):
    blocks = extract(f"data/synthetic/contract_{i}.docx")
    pred = segment_clauses(blocks)
    with open(f"data/synthetic/contract_{i}_gt.json", encoding="utf-8") as f:
        gt = json.load(f)
    p, r = score([c.text for c in pred], [g["text"] for g in gt])
    precisions.append(p); recalls.append(r)
    print(f"contract_{i}: precision={p:.2f} recall={r:.2f} pred={len(pred)} true={len(gt)}")

print(f"\nMEAN precision={sum(precisions)/len(precisions):.2f} recall={sum(recalls)/len(recalls):.2f}")