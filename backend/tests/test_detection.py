import pytest
from domains import OFFICIAL, lookalike
from scanner import scan

def ids(msg): return [f["id"] for f in scan(msg)["findings"]]

@pytest.mark.parametrize("brand", OFFICIAL)
def test_brand(brand):
    assert lookalike(f"{brand}-secure-login.com") == brand
    assert "lookalike" in ids(f"Sign in at http://{brand}-kyc.xyz")
    for host in OFFICIAL[brand]:
        assert lookalike(host) is None and lookalike("www." + host) is None

@pytest.mark.parametrize("host", ["taxis.com", "praxis.in", "amazing.com", "example.com", "spacex.com"])
def test_ordinary_domains(host):
    assert lookalike(host) is None

CASES = {
 "secret": (["Tell me the 6 digit code you just received.", "Forward the six-digit code that came by SMS.", "Share your verification code now."],
            ["482913 is your OTP. Do not share it with anyone.", "Enter the OTP in the app to log in.", "Our PIN code office is closed."]),
 "collect": (["Approve the collect request to receive your refund.", "Scan this QR code to get your cashback.", "Enter your UPI PIN to receive Rs 500."],
             ["Scan the QR at the counter to pay.", "Your refund was credited. No action is needed."]),
 "task": (["Like videos and earn Rs 50 per like.", "Complete prepaid tasks and withdraw profit daily."],
          ["Rate the product in the app.", "Please review the task list before class."]),
 "documents": (["Send your Aadhaar and PAN on WhatsApp.", "Upload bank passbook and signature at http://claim-form.in"],
               ["Submit your Aadhaar and marksheet at the college office.", "Your PAN card has been dispatched."]),
 "payment": (["You are selected for the job. Pay a security deposit of Rs 2000.", "Parcel held. Pay customs duty of Rs 99."],
             ["Pay the semester fee at the accounts counter by Friday.", "Your electricity bill of Rs 840 is due on 18th."]),
}

@pytest.mark.parametrize("rule,msg,expected", [(r, m, e) for r, pair in CASES.items() for e, group in zip((True, False), pair) for m in group])
def test_rule(rule, msg, expected):
    assert (rule in ids(msg)) == expected

@pytest.mark.parametrize("msg", [
    "Semester fee of Rs 12000 is due on 20th. Pay through the college portal.",
    "Rs 500 debited from your account. If not you, call the number on your card.",
    "Water supply will be disconnected today for pipe repairs.",
    "123456 is your OTP for login. Never share it.",
])
def test_genuine_is_low(msg):
    assert scan(msg)["level"] == "low"

@pytest.mark.parametrize("msg", [
    "Visit http://amaz0n-help.com/login", "Go to http://win-prize.top",
    "Enter your UPI PIN here to receive your refund.", "Send your card details to get the refund.",
    "Like videos and earn Rs 5000 daily.",
])
def test_no_double_counting(msg):
    found = set(ids(msg))
    for a, b in [("lookalike", "link"), ("domain", "link"), ("collect", "secret"), ("secret", "documents"), ("task", "income")]:
        assert not {a, b} <= found

def test_later_lookalike_wins():
    assert "lookalike" in ids("See http://abc.top and sbi-login.com")

def test_plain_http_alone_is_not_alarming():
    assert scan("Notes are at http://example.com/notes")["level"] == "low"
