"""Run from backend/: python eval/evaluate.py. Positive = score of 25 or more."""
import csv, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from scanner import scan

rows = list(csv.DictReader(open(pathlib.Path(__file__).with_name("dataset.tsv"), encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
for source in sorted({r["source"] for r in rows}):
    n = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    for r in (r for r in rows if r["source"] == source):
        pred, truth = scan(r["message"])["score"] >= 25, r["label"] == "1"
        key = ("t" if pred == truth else "f") + ("p" if pred else "n")
        n[key] += 1
        if pred != truth:
            print(key.upper(), r["category"], "|", r["message"])
    tp, fp, fn, tn = n.values()
    p, rc = tp / (tp + fp or 1), tp / (tp + fn or 1)
    print(f"{source}: {n} precision={p:.2f} recall={rc:.2f} f1={2*p*rc/(p+rc or 1):.2f} fpr={fp/(fp+tn or 1):.2f}")
