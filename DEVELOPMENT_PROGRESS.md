# Development progress

## Completed and tested
- Engine fixes: "blocked today", pressure cap (threat+urgency max 30), job/scholarship fee weighting,
  "never share" bypass, non-English shown as uncertain. Files: backend/scanner.py
- Demo API no longer returns scam labels (backend/main.py)
- 28 pytest tests pass
- Redesigned landing and scanner pages, evidence highlighting, mobile bottom navigation
- Headless Chromium, 1280px and 375px: navigation, sample, custom message, simulated API 500,
  no page errors, no horizontal overflow (10 checks; script not in the repo)

## Implemented, not fully tested
- CI workflow (never run on GitHub), security headers, evidence cards on real phones
- No test in Firefox/Safari, no accessibility audit

## Remaining
Rate limiting, request body size limit, independent evaluation set, competitor and architecture docs,
dashboard, light theme, shadcn/ui (not used yet), URL/OCR/QR/phone, Telugu, deployment.

## Known limitations
English keyword rules; rewording evades them. Sample messages were used for tuning, so no accuracy claim.
Only the first suspicious link is reported; bare domains are not detected.

## Run
    python3 -m venv .venv && . .venv/bin/activate && pip install -r backend/requirements.txt
    cd backend && uvicorn main:app --port 8000     # tests: python -m pytest
    cd frontend && npm ci && npm run dev           # second terminal, http://localhost:3000

## GitHub (keeps history; needs an empty repository)
    git remote add origin <url> && git push -u origin main
