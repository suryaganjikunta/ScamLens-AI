"""Explainable rule-based scam message scanner. Heuristic, not proof."""
import re
from urllib.parse import urlsplit

# (id, title, weight, pattern, why)
RULES = [
 ("secret", "Asks for a secret code or password", 45,
  r"\b(share|send|tell|reply with|enter|confirm|verify)\b[^.!?\n]{0,40}\b(otp|pin|cvv|password|verification code)\b",
  "Genuine organisations do not ask you to hand over these."),
 ("threat", "Threatens a penalty or loss", 20,
  r"\b(blocked|suspended|deactivated|frozen|disconnected|arrest|legal action|penalty)\b",
  "Fear is used to stop you checking."),
 ("urgency", "Pushes you to act fast", 15,
  r"\b(urgent(ly)?|immediately|within \d+ ?(hours?|hrs?|minutes?|mins?)|expires? (today|tonight)|act now)\b",
  "Time pressure is a common manipulation tactic."),
 ("prize", "Promises a prize or easy money", 30,
  r"\b(you(’|'| ha)ve won|you won|lottery|jackpot|claim your (prize|reward)|work from home and earn|guaranteed returns?)\b",
  "Unexpected winnings and guaranteed income are classic bait."),
 ("payment", "Asks for money or a transfer", 25,
  r"\b(pay|send|transfer|deposit)\b[^.!?\n]{0,40}(\bfee\b|\bmoney\b|\bupi\b|\bgift ?cards?\b|\bbitcoin\b|\bcrypto\b|₹|\brs\.? ?\d|\$\d)",
  "Upfront payments are hard to recover."),
 ("upipin", "Asks for UPI PIN to receive money", 45, r"\bupi pin\b[^.!?\n]{0,30}\b(receive|get)\b|\b(receive|get)\b[^.!?\n]{0,40}\bupi pin\b",
  "You never need a UPI PIN to receive money."),
 ("remote", "Asks you to install remote access", 45, r"\b(install|download)\b[^.!?\n]{0,30}\b(anydesk|teamviewer|quicksupport|apk)\b",
  "It can give a stranger control of your phone."),
 ("income", "Unrealistic earnings", 25, r"\bearn\b[^.!?\n]{0,30}(₹|rs\.? ?)[\d,]+[^.!?\n]{0,15}\b(daily|per day|a day)\b|\bno interview\b",
  "Large pay for little effort is common bait."),
 ("verify", "Asks you to verify an account or KYC", 20,
  r"\b(update|verify|complete)\b[^.!?\n]{0,30}\b(kyc|account|pan)\b",
  "Often leads to a fake login page."),
]
WARNING = re.compile(r"\bno (registration |application )?fees?\b|\b(never|do not|don't|don’t)\s+(share|send|tell|disclose)\b[^.!?\n]*", re.I)
LINK = re.compile(r"(?:https?://|www\.)[^\s<>\"']+|\b(?:bit\.ly|tinyurl\.com|t\.co|cutt\.ly)/\S+", re.I)
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "cutt.ly", "is.gd", "rb.gy"}

BANDS = [(75, "critical"), (50, "high"), (25, "caution"), (0, "low")]
GENERAL = ["Do not share OTPs, PINs or passwords.", "Contact the sender using details you find yourself."]
# context: (pattern, advice); first match wins
CONTEXTS = {
 "UPI payment": (r"\bupi\b|collect request", ["Never enter a UPI PIN to receive money.", "Decline unexpected collect requests.", "Check your balance in your own bank app."]),
 "Banking and KYC": (r"\b(kyc|bank|account|pan card)\b", ["Do not open the message’s link.", "Check in your bank’s official app or call the number on your card."]),
 "Scholarship": (r"scholarship", ["Do not pay to receive a scholarship without checking.", "Confirm with your college or the official scholarship portal."]),
 "Internship or job": (r"\b(intern(ship)?s?|job|hiring|recruit\w*|salary|work from home)\b", ["Check the company’s official careers page.", "Do not pay registration or interview fees."]),
 "Parcel delivery": (r"\b(parcel|courier|delivery|package)\b", ["Track the parcel in the seller’s or courier’s own app.", "Do not pay fees through a message link."]),
 "Government scheme": (r"\b(government|govt|yojana|scheme|subsidy)\b", ["Look up the scheme on an official .gov.in site.", "Do not send Aadhaar or bank details."]),
 "Lottery or prize": (r"\b(lottery|prize|winner|won|jackpot)\b", ["Do not pay to claim a prize.", "Ignore prizes from contests you did not enter."]),
 "Customer support": (r"customer (care|support)|helpline|anydesk|refund", ["Do not install apps a caller asks for.", "Find support numbers in the official app."]),
}

def link_issues(url: str) -> list[str]:
    try:
        p = urlsplit(url if "://" in url else "http://" + url)
        host = (p.hostname or "").removeprefix("www.")
    except ValueError:
        return ["is malformed"]
    checks = [
        (host in SHORTENERS, "hides its destination behind a shortener"),
        (bool(re.fullmatch(r"[\d.]+", host)), "uses a raw IP address"),
        ("xn--" in host or not host.isascii(), "may use lookalike characters"),
        ("@" in p.netloc, "contains '@', which disguises the real site"),
        (url.lower().startswith("http://"), "is not encrypted (http)"),
    ]
    return [msg for hit, msg in checks if hit]

def scan(message: str) -> dict:
    text = WARNING.sub(" ", message)  # "never share your OTP" is advice
    findings = []
    for rule_id, title, weight, pattern, why in RULES:
        if m := re.search(pattern, text, re.I):
            findings.append(dict(id=rule_id, title=title, weight=weight, evidence=m.group(0), why=why))
    for url in LINK.findall(message):
        url = url.rstrip(".,;:!?)")
        if issues := link_issues(url):
            findings.append(dict(id="link", title="Suspicious link", weight=30,
                                 evidence=url, why="This link " + "; ".join(issues) + "."))
            break
    score = min(100, sum(f["weight"] for f in findings))
    level = next(name for floor, name in BANDS if score >= floor)
    if not findings and len(message.split()) < 4:
        level = "uncertain"
    context = next((k for k, v in CONTEXTS.items() if re.search(v[0], message, re.I)), "general")
    return {"score": score, "level": level, "findings": findings, "context": context,
            "advice": CONTEXTS.get(context, (None, GENERAL))[1],
            "reassuring": ["Warns you not to share secrets. Scammers can copy this, so the score is unchanged."]
            if re.search(r"\b(never|do not|don't)\s+share\b", message, re.I) else []}
