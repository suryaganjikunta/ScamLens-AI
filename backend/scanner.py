"""Explainable rule-based scam message scanner. Heuristic, not proof."""
import re
from urllib.parse import urlsplit
from domains import BARE, RISKY_TLD, lookalike
from intent import intents

# (id, title, weight, pattern, why)
RULES = [
 ("threat", "Threatens a penalty or loss", 20,
  r"\byour\b[^.!?\n]{0,40}\b(account|card|sim|number|service|connection|power|electricity|kyc|upi|wallet|net banking|benefit)\b[^.!?\n]{0,40}\b(blocked|locked|restricted|suspended|deactivated|frozen|disconnected|stops)\b(?! at your request)|\b(arrest\w*|police case|legal action|penalty)\b",
  "Fear is used to stop you checking."),
 ("urgency", "Pushes you to act fast", 15,
  r"\b(urgent(ly)?|immediately|within \d+ ?(hours?|hrs?|minutes?|mins?)|act now|last chance|before midnight)\b|\b(blocked (?=today|tonight)|suspended (?=today|tonight)|disconnected (?=today|tonight)|expir\w*|pay|click|verify|update|claim)[^.!?\n]{0,30}\b(today|tonight|now)\b",
  "Time pressure is a common manipulation tactic."),
 ("prize", "Promises a prize or easy money", 30,
  r"\b(you(’|'| ha)ve won|you won|lottery|jackpot|claim your (prize|reward)|work from home and earn|guaranteed returns?)\b",
  "Unexpected winnings and guaranteed income are classic bait."),
 ("remote", "Asks you to install remote access", 45, r"\b(install|download)\b[^.!?\n]{0,30}\b(anydesk|teamviewer|quicksupport|apk)\b",
  "It can give a stranger control of your phone."),
 ("income", "Unrealistic earnings", 25, r"\bearn\b[^.!?\n]{0,30}(₹|rs\.? ?)[\d,]+[^.!?\n]{0,15}\b(daily|per day|a day)\b|\bno (interview|exam)\b|\bguaranteed (job|placement|selection|internship|scholarship)\b",
  "Large pay for little effort is common bait."),
 ("verify", "Asks you to verify an account or KYC", 20,
  r"\b(update|verify|complete)\b[^.!?\n]{0,30}\b(kyc|account|pan)\b",
  "Often leads to a fake login page."),
]
# A protective clause is masked only as far as its own verb and object. It ends at
# punctuation, a contrast word, or the NEXT action verb, so later requests survive.
_VERB = r"(?:share|send|tell|disclose|reveal|give|provide|enter|type|forward|click|pay|install|download|verify|update|reply|call|confirm)"
_NEG = (r"(?:never|do not|don[’']t|(?:will )?never asks?(?: you)?(?: to| for)?|"
        r"(?:fraudsters|scammers)(?: may| might| will)? ask(?: you)?(?: to| for)?)")
_STOP = rf"\b(?:{_VERB}|but|however|instead|then|so|except|unless|please|kindly)\b"
WARNING = re.compile(rf"\b{_NEG}\s+{_VERB}(?:\s*(?:,|or|and)\s*(?:share|send|tell|disclose|reveal|forward))*"
                     rf"(?:(?!{_STOP})[^.!?;,:\n])*", re.I)
NO_FEE = re.compile(r"\bno (?:registration |application )?fees?\b", re.I)
SECRET_WORD = re.compile(r"\b(otp|pin|cvv|password|verification code)\b", re.I)
# "send it" refers back to a secret mentioned elsewhere in the message
FOLLOW_UP = r"\b(share|send|tell|enter|give|forward)\s+(it|that|this|them)\b"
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
 "Online shopping": (r"\\b(order|sale|amazon|flipkart)\\b", ["Check orders only in the shop’s own app."]),
 "Impersonation": (r"new number|police|principal|officer|manager", ["Call the person on a number you already have."]),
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

def merge(findings: list) -> None:
    """One piece of evidence is scored once."""
    by = {f["id"]: f for f in findings}
    web, link = by.get("lookalike") or by.get("domain"), by.get("link")
    if web and link and web["evidence"] in link["evidence"]:
        web["weight"] = max(web["weight"], link["weight"])
        web["why"] += " " + link["why"]
        findings.remove(link)
    if "collect" in by and "secret" in by and by["secret"]["evidence"] == by["collect"]["evidence"]:
        findings.remove(by["secret"])
    if "task" in by and "income" in by:
        findings.remove(by["income"])

def scan(message: str) -> dict:
    text = NO_FEE.sub(" . ", WARNING.sub(" . ", message))
    findings = []
    for rule_id, title, weight, pattern, why in RULES:
        if m := re.search(pattern, text, re.I):
            findings.append(dict(id=rule_id, title=title, weight=weight, evidence=m.group(0), why=why))
    if SECRET_WORD.search(message) and not any(f["id"] == "secret" for f in findings):
        if m := re.search(FOLLOW_UP, text, re.I):
            findings.append(dict(id="secret", title="Asks for a secret code or password", weight=45,
                                 evidence=m.group(0), why="Genuine organisations do not ask you to hand over these."))
    for rid, title, weight, evidence, why in intents(text):
        if not any(f["id"] == rid for f in findings):
            findings.append(dict(id=rid, title=title, weight=weight, evidence=evidence.strip(), why=why))
    hosts = []
    for url in BARE.findall(message):
        host = (urlsplit("http://" + url.split("/")[0]).hostname or "").removeprefix("www.")
        hosts.append((url.rstrip(".,"), host, lookalike(host)))
    if hit := next((h for h in hosts if h[2]), None):
        findings.append(dict(id="lookalike", title="Lookalike web address", weight=40, evidence=hit[0],
                             why=f"It resembles {hit[2]} but is not an official address on our list."))
    elif hit := next((h for h in hosts if h[1].endswith(RISKY_TLD)), None):
        findings.append(dict(id="domain", title="Unusual web address ending", weight=15, evidence=hit[0],
                             why="Cheap endings like this are often used in scams."))
    for url in LINK.findall(message):
        url = url.rstrip(".,;:!?)")
        if issues := link_issues(url):
            findings.append(dict(id="link", title="Suspicious link", weight=10 if issues == ["is not encrypted (http)"] else 30,
                                 evidence=url, why="This link " + "; ".join(issues) + "."))
            break
    context = next((k for k, v in CONTEXTS.items() if re.search(v[0], message, re.I)), "general")
    merge(findings)
    # threat and urgency are both pressure, so together they count at most 30
    pressure = [f for f in findings if f["id"] in ("threat", "urgency")]
    if sum(f["weight"] for f in pressure) > 30:
        pressure[1]["weight"] = 30 - pressure[0]["weight"]
    score = min(100, sum(f["weight"] for f in findings))
    level = next(name for floor, name in BANDS if score >= floor)
    if not findings and len(message.split()) < 4:
        level = "uncertain"
    letters = [c for c in message if c.isalpha()]
    if score < 25 and letters and sum(c.isascii() for c in letters) / len(letters) < 0.6:
        level = "uncertain"  # rules read English only
    return {"score": score, "level": level, "findings": findings, "context": context,
            "advice": CONTEXTS.get(context, (None, GENERAL))[1],
            "reassuring": ["Warns you not to share secrets. Scammers can copy this, so the score is unchanged."]
            if WARNING.search(message) else []}
