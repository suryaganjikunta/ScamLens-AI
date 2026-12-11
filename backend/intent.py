"""Intent checks: what is the reader asked to do, with what, and for what reason?"""
import re

def has(pattern, text):
    return re.search(pattern, text, re.I)

ASK = r"\b(share|send|tell|read out|give|forward|provide|submit|upload|reply with|whatsapp)\b"
SECRET = r"\b(otp|cvv|upi pin|pin|password|verification code|card (number|details)|(\d|four|six)[- ]digit (code|number)|code (that )?(came|sent|received|you (got|received)))\b"
DOCS = r"\b(aadhaar|pan|passbook|mark ?sheets?|bank details|signature|id proof|income certificate)\b"
REMOTE_CHANNEL = r"https?://|www\.|\b[\w-]+\.(com|in|xyz|top|live|click|shop|info)\b|\b(whatsapp|telegram|msg|dm)\b"
IN_PERSON = r"\b(office|counter|section|branch|cent(re|er)|first day|(college|official|student) portal)\b"
MONEY = r"(₹|\brs\.? ?\d|\binr\b|\$\d)"
FEE = r"\b(fee|charges?|deposit|duty|gst|security amount|uniform charge)\b"
HOOK = r"\b(scholarship|loan|prize|winner|lucky draw|job|internship|placement|certificate|parcel|package|customs|selected|shortlisted|sanctioned|release|disburse|refund|withdraw|claim|grant)\b"
ADVICE = ("Genuine organisations do not ask for this.", "Receiving money never needs your approval, scan or PIN.")

def intents(text: str):
    """Yield (id, title, weight, evidence, why). Checks work sentence by sentence."""
    remote = has(REMOTE_CHANNEL, text)
    for s in re.split(r"(?<=[.!?])\s+|\n", text):
        secret = has(SECRET, s)
        if secret and (has(ASK, s) or ((remote or has(r"\bhere\b", s)) and has(r"\b(enter|confirm|verify|update)\b", s))):
            yield "secret", "Asks for a secret code or card detail", 45, s, ADVICE[0]
        incoming = has(r"\b(receive|get|refund|cashback|credit|return|pay you)\b", s)
        action = has(r"\b(approve|accept|scan)\b[^.!?]{0,30}\b(request|qr|code)\b|\benter\b[^.!?]{0,15}\bpin\b", s) \
            or (has(r"\bscan\b[^.!?]{0,15}\bqr\b", text) and has(r"\bpay you\b", text))
        if incoming and action:
            yield "collect", "Asks you to act in order to receive money", 50, s, ADVICE[1]
        docs = {m.group(0).lower() for m in re.finditer(DOCS, s, re.I)}
        if docs and has(ASK, s) and not has(IN_PERSON, s) and (remote or len(docs) > 1):
            yield "documents", "Collects identity or bank documents", 35, s, "Documents sent this way can be misused."
    task = has(r"\b(lik(e|ing)|rat(e|ing)|review(ing)?|subscrib\w+|follow(ing)?|(prepaid|simple) tasks?)\b", text)
    pay = has(r"\bearn\b|\bcommission\b|\bper (like|review|task|video)\b|\bwithdraw\b|paid daily|\bget (rs\.? ?|₹)\d+", text)
    if task and pay:
        yield "task", "Pays for trivial online tasks", 45, task.group(0), "Task scams pay a little, then demand deposits."
    for s in re.split(r"(?<=[.!?])\s+|\n", text):
        asked = has(r"\b(pay|send|transfer|deposit)\b|\b(required|payable)\b", s)
        thing = has(FEE, s) or has(MONEY, s) or has(r"\bgift cards?\b|\bmoney\b", s)
        if not (asked and thing):
            continue
        if has(IN_PERSON, s) and not remote:
            continue
        if has(HOOK, text) and (has(FEE, s) or has(r"\bdeposit\b", s)):
            yield "payment", "Money demanded before a benefit", 40, s, "Advance fees are a major warning sign."
        elif has(r"\bgift cards?\b|new number|\bupi\b|verify your funds|\bbitcoin\b|\bcrypto\b", text):
            yield "payment", "Unusual request for money", 35, s, "Confirm by calling a number you already know."
