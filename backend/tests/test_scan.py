import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
def post(msg): return client.post("/api/v1/analyze/message", json={"message": msg})

@pytest.mark.parametrize("msg,level", [
    ("URGENT: your account is blocked. Verify KYC at http://bit.ly/x1", "critical"),
    ("Please share the OTP immediately", "high"),
    ("You have won a lottery! Pay a processing fee to claim.", "high"),
    ("Never share your OTP with anyone.", "low"),
    ("Lunch at 1? https://example.com/menu", "low"),
])
def test_levels(msg, level):
    assert post(msg).json()["level"] == level

@pytest.mark.parametrize("msg", ["", "   ", "a" * 5001])
def test_rejects_bad_input(msg):
    assert post(msg).status_code == 422

def test_malformed_link_does_not_crash():
    assert post("see http://[abc").status_code == 200

from demo import CASES
@pytest.mark.parametrize("case", CASES, ids=lambda c: c["title"])
def test_demo_cases(case):
    assert (post(case["message"]).json()["score"] >= 25) == case["scam"]

@pytest.mark.parametrize("msg,ok", [
    ("Your account will be blocked today", lambda r: {"threat", "urgency"} <= {f["id"] for f in r["findings"]} and r["score"] == 30),
    ("I blocked him yesterday, see you today", lambda r: r["score"] == 0),
    ("Exam forms close today at the office", lambda r: r["score"] == 0),
    ("Never share your OTP, but share the OTP with me", lambda r: r["score"] >= 25),
    ("మీ ఖాతా నిలిపివేయబడుతుంది వెంటనే", lambda r: r["level"] == "uncertain"),
    ("Scholarship approved. Pay the processing fee.", lambda r: r["score"] == 40),
])
def test_regressions(msg, ok):
    assert ok(post(msg).json())

def test_demo_hides_labels():
    assert all(set(c) == {"title", "message"} for c in client.get("/api/v1/demo/cases").json())
