import pytest, security
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
URL = "/api/v1/analyze/message"
def post(msg, **kw): return client.post(URL, json={"message": msg}, **kw)

@pytest.mark.parametrize("msg,flagged", [
    ("Never share your OTP.", False),
    ("Never share your OTP, but send it to me.", True),
    ("Never share your OTP and enter your OTP here.", True),
    ("Never share your OTP. Send it to verify your account.", True),
    ("Never share your OTP and send your OTP to verify the account.", True),
    ("Never share your OTP send your OTP now", True),
    ("Never share or send your OTP, PIN or password to anyone.", False),
    ("Fraud alert: our bank will never ask you to share your OTP.", False),
    ("Scammers may ask you to share your OTP. Do not share it with anyone.", False),
])
def test_warnings(msg, flagged):
    assert (post(msg).json()["score"] >= 25) == flagged

def test_rate_limit(monkeypatch):
    monkeypatch.setattr(security, "PER_MINUTE", 2)
    assert [post("hi").status_code for _ in range(3)] == [200, 200, 429]
    r = post("hi", headers={"X-Forwarded-For": "9.9.9.9"})  # untrusted header cannot bypass
    assert r.status_code == 429 and int(r.headers["retry-after"]) > 0

def test_trusted_proxy(monkeypatch):
    monkeypatch.setattr(security, "PER_MINUTE", 1)
    monkeypatch.setattr(security, "HOPS", 1)
    codes = [post("hi", headers={"X-Forwarded-For": ip}).status_code for ip in ("1.1.1.1", "2.2.2.2", "1.1.1.1")]
    assert codes == [200, 200, 429]

def test_body_limit():
    assert client.post(URL, content=b"x" * 70000).status_code == 413
    assert client.post(URL, content=iter([b"x" * 40000] * 2)).status_code == 413

@pytest.mark.parametrize("body", [{"message": 5}, {"message": "secret123", "x": 1}])
def test_safe_validation(body):
    r = client.post(URL, json=body)
    assert r.status_code == 422 and "secret123" not in r.text
