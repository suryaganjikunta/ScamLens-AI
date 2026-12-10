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
 ("verify", "Asks you to verify an account or KYC", 20,
  r"\b(update|verify|complete)\b[^.!?\n]{0,30}\b(kyc|account|pan)\b",
  "Often leads to a fake login page."),
]
WARNING = re.compile(r"\b(never|do not|don't|don’t)\s+(share|send|tell|disclose)\b[^.!?\n]*", re.I)
LINK = re.compile(r"(?:https?://|www\.)[^\s<>\"']+|\b(?:bit\.ly|tinyurl\.com|t\.co|cutt\.ly)/\S+", re.I)
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "cutt.ly", "is.gd", "rb.gy"}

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
    level = "high" if score >= 60 else "suspicious" if score >= 30 else "low"
    return {"score": score, "level": level, "findings": findings}
