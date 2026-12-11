"""Rate limit and body-size guard. Counters are in memory: one process only."""
import os, time
from collections import deque
from starlette.responses import JSONResponse

PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "20"))
GLOBAL_PER_MINUTE = int(os.getenv("RATE_LIMIT_GLOBAL_PER_MINUTE", "300"))
MAX_BODY = int(os.getenv("MAX_BODY_BYTES", "65536"))
# Number of trusted proxies that append to X-Forwarded-For. 0 ignores the header.
HOPS = int(os.getenv("TRUSTED_PROXY_HOPS", "0"))
ORIGINS = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()]
hits: dict[str, deque] = {}

def retry_after(key: str, limit: int, now: float) -> int:
    q = hits.setdefault(key, deque())
    while q and q[0] <= now - 60:
        q.popleft()
    if len(q) >= limit:
        return int(q[0] + 60 - now) + 1
    q.append(now)
    return 0

def client_key(scope) -> str:
    if HOPS:
        header = b",".join(v for k, v in scope["headers"] if k == b"x-forwarded-for").decode("latin-1")
        parts = [p.strip() for p in header.split(",") if p.strip()]
        if len(parts) >= HOPS:
            return parts[-HOPS][:64]
    return (scope.get("client") or ("unknown",))[0]

class Guard:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        async def secure_send(msg):
            if msg["type"] == "http.response.start":
                msg["headers"] = [*msg.get("headers", []), (b"x-content-type-options", b"nosniff"),
                                  (b"cache-control", b"no-store")]
            await send(msg)

        async def reject(status, detail, headers=None):
            await JSONResponse({"detail": detail}, status, headers)(scope, receive, secure_send)

        if scope["method"] != "POST" or not scope["path"].startswith("/api/v1/analyze"):
            return await self.app(scope, receive, secure_send)
        now = time.monotonic()
        if len(hits) > 10000:  # bound memory
            for k in [k for k, q in hits.items() if not q or q[-1] <= now - 60]:
                del hits[k]
        wait = (retry_after("ip:" + client_key(scope), PER_MINUTE, now)
                or retry_after("all", GLOBAL_PER_MINUTE, now))
        if wait:
            return await reject(429, f"Too many checks. Try again in {wait} seconds.", {"Retry-After": str(wait)})
        body, more = b"", True
        while more:
            msg = await receive()
            if msg["type"] == "http.disconnect":
                return
            body += msg.get("body", b"")
            more = msg.get("more_body", False)
            if len(body) > MAX_BODY:
                return await reject(413, "Request is too large.")
        sent = False

        async def replay():
            nonlocal sent
            if sent:
                return await receive()
            sent = True
            return {"type": "http.request", "body": body, "more_body": False}

        await self.app(scope, replay, secure_send)
