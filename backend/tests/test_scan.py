import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
def post(msg): return client.post("/api/scan", json={"message": msg})

@pytest.mark.parametrize("msg,level", [
    ("URGENT: your account is blocked. Verify KYC at http://bit.ly/x1", "high"),
    ("Please share the OTP immediately", "high"),
    ("You have won a lottery! Pay a processing fee to claim.", "suspicious"),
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
