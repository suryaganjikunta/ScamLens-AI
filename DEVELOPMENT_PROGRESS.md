# Development progress

## Detection (this phase)
- New: backend/intent.py (request + target + reason checks), backend/domains.py (lookalike domains)
- Data: backend/eval/dev.tsv (40), test.tsv (40), all synthetic and anonymised; 0 real messages
- Add real rows with source=real in the same format after removing names, numbers and emails.
  The script only catches 10-digit numbers and email addresses.

## Results (positive = score >= 25; see evaluate.py output for the latest run)
| Run | Precision | Recall | F1 | FPR | TP FN FP TN |
|---|---|---|---|---|---|
| Test, old rules | 0.83 | 0.50 | 0.62 | 0.10 | 10 10 2 18 |
| Dev, old rules | 0.78 | 0.35 | 0.48 | 0.10 | 7 13 2 18 |
| Dev, new logic | 1.00 | 1.00 | 1.00 | 0.00 | 20 0 0 20 |
| Test, new logic | 0.95 | 0.95 | 0.95 | 0.05 | 19 1 1 19 |

pytest: 92 passed in 0.33s

## Why these numbers are NOT accuracy claims
One author wrote the rules and both sets. The test file was committed before the rule changes and its
errors were never listed, but its wording was known to the author while writing the rules, so test
scores are very likely inflated. Its aggregate result was seen once before two small dev-driven fixes.

## Limitations
- English only; paraphrases and unfamiliar wording evade rules
- Lookalike check covers 11 brands and an incomplete official-domain list
- Earlier safeguards (rate limit, body limit) unchanged; limits are in memory
- CI has never run on GitHub; nothing pushed

## Next
Collect real messages; freeze a new test set written by someone who has not seen the rules.

## Run
    cd backend && uvicorn main:app --port 8000 --no-proxy-headers
    python -m pytest && python eval/evaluate.py
    cd frontend && npm ci && npm run dev

## Release checks
- Fixed: "verification code" regression, double-counted findings, "taxis.com" lookalike false alarm,
  later lookalike ignored, plain http scored too high
- 92 tests pass in a fresh virtualenv; clean npm ci + build; npm audit clean
- Headless Chromium desktop and 375px: 10 checks pass (script is outside the repo)
- Evaluation scores unchanged after fixes (synthetic only)
- Not done: deployment, GitHub push/CI, real phones, other browsers, accessibility, real-message evaluation
- New known limit: short brands (SBI, Axis) match only exact or listed forms
