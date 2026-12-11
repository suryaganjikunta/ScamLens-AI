# Development progress

## Completed and tested
- Warning masking fixed; "send it" follow-ups detected (backend/scanner.py)
- Rate limit (429 + Retry-After), body limit (413), strict validation, no input echo,
  optional CORS, API headers (backend/security.py, main.py)
- 42 pytest tests pass; Next.js production build succeeds
- Evaluation harness: backend/eval/

## Evaluation (synthetic, 12 scam + 12 legitimate, threshold score >= 25)
TP 4, FN 8, FP 2, TN 10. Precision 0.67, recall 0.33, F1 0.44, false-positive rate 0.17.
Written by the developer who wrote the rules, so NOT independent, and far too small to generalise.
Real-world examples collected: none. Rules were not tuned on this set. Once its failures are used
to change rules, it becomes a development set and a new test set is needed.

## Known limitations
- Misses: lookalike domains, paraphrased code requests, collect-request and QR refunds,
  "security amount", task scams, document harvesting
- False alarms: fee reminders, utility disconnection notices
- "Enter your OTP" in a genuine login prompt is flagged
- Rate limit is in memory: one process, resets on restart, no Redis option
- Behind the Next.js proxy all users share one per-IP limit until TRUSTED_PROXY_HOPS is set.
  Verify the right value on the real host; a wrong value allows spoofing or shared limits

## Remaining
Improve recall (collect real anonymised messages first), deployment, docs set, dashboard, light theme,
new modules. CI has never run on GitHub.

## Run
    python3 -m venv .venv && . .venv/bin/activate && pip install -r backend/requirements.txt
    cd backend && uvicorn main:app --port 8000 --no-proxy-headers
    python -m pytest && python eval/evaluate.py
    cd frontend && npm ci && npm run dev

## GitHub (needs an empty repository)
    git remote add origin <url> && git push -u origin main
