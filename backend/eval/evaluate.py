"""python eval/evaluate.py. Errors are listed for dev only, so the test set stays unseen."""
import csv, pathlib, re, sys
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here.parent))
from scanner import scan

for split in ("dev", "test"):
    rows = list(csv.DictReader(open(here / f"{split}.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    for source in sorted({r["source"] for r in rows}):
        c = dict.fromkeys(["tp", "fn", "fp", "tn"], 0)
        for r in (r for r in rows if r["source"] == source):
            assert not re.search(r"\d{10}|\S@\S+\.\w", r["message"]), "anonymise phone numbers and emails"
            pred, truth = scan(r["message"])["score"] >= 25, r["label"] == "1"
            c[("t" if pred == truth else "f") + ("p" if pred else "n")] += 1
            if split == "dev" and pred != truth:
                print("  miss:" if truth else "  false alarm:", r["message"])
        tp, fn, fp, tn = c.values()
        p, rc = tp / (tp + fp or 1), tp / (tp + fn or 1)
        print(f"{split}/{source} n={sum(c.values())} precision={p:.2f} recall={rc:.2f} f1={2*p*rc/(p+rc or 1):.2f} fpr={fp/(fp+tn or 1):.2f}")
        print(f"             flagged  not\n  scam       {tp:7}{fn:5}\n  genuine    {fp:7}{tn:5}")
