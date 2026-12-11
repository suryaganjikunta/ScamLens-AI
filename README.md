# ScamLens AI
Explainable, rule-based scam message checker (English only). Needs Python 3.12 and Node 22.

## Run locally (from the repository root)
    python3 -m venv .venv && . .venv/bin/activate && pip install -r backend/requirements.txt
    cd backend && uvicorn main:app --port 8000 --no-proxy-headers
Second terminal:

    cd frontend && npm ci && npm run build && npm start    # http://localhost:3000

## Test
    cd backend && python -m pytest && python eval/evaluate.py
    cd frontend && npm run build

## Deploy (not yet performed)
**Backend, Render web service**
- Root directory `backend`; build `pip install -r requirements.txt`
- Start `uvicorn main:app --host 0.0.0.0 --port $PORT --no-proxy-headers` (one worker; limits are in memory)
- Environment: `PYTHON_VERSION=3.12.3`, `RATE_LIMIT_PER_MINUTE=120`, `RATE_LIMIT_GLOBAL_PER_MINUTE=300`,
  `MAX_BODY_BYTES=65536`, `TRUSTED_PROXY_HOPS=0`; leave `ALLOWED_ORIGINS` unset

**Frontend, Vercel**
- Root directory `frontend`; set `API_URL=https://<service>.onrender.com` BEFORE building (redeploy if it changes)

**Why these values**
- The browser only calls the Vercel site, which forwards to Render, so CORS is not needed.
- `TRUSTED_PROXY_HOPS=0` ignores `X-Forwarded-For`, which callers can forge. Users therefore may share
  one limit, hence 120. Raise the hop count only after confirming from real requests, both via Vercel and
  direct to Render, that the chosen entry cannot be forged.
- The Render URL and `/docs` are publicly reachable.

**After deploying:** open `/api/v1/health` through the Vercel domain, run one sample, and check what the hosts log.
