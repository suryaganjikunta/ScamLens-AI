# ScamLens AI

Explainable scam message scanner (rule-based, English only).

    # backend
    python3 -m venv .venv && . .venv/bin/activate
    pip install -r backend/requirements.txt
    cd backend && uvicorn main:app --port 8000 --no-proxy-headers
    # frontend (second terminal, Node 22)
    cd frontend && npm ci && npm run dev    # http://localhost:3000

Tests: `cd backend && python -m pytest`
