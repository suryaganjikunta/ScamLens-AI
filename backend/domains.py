"""Lookalike-domain check against a small list of official domains (incomplete by nature)."""
import re

OFFICIAL = {
    "sbi": {"sbi.co.in", "onlinesbi.sbi"}, "hdfc": {"hdfcbank.com"}, "icici": {"icicibank.com"},
    "axis": {"axisbank.com"}, "paytm": {"paytm.com"}, "phonepe": {"phonepe.com"},
    "amazon": {"amazon.in", "amazon.com"}, "flipkart": {"flipkart.com"},
    "indiapost": {"indiapost.gov.in"}, "incometax": {"incometax.gov.in"}, "fedex": {"fedex.com"},
}
BARE = re.compile(r"(?<![@\w.-])(?:[a-z0-9-]+\.)+(?:com|in|net|org|xyz|top|live|click|shop|info|sbi)\b(?:/\S*)?", re.I)
RISKY_TLD = (".xyz", ".top", ".click", ".live", ".shop", ".info")

def one_edit(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return a[i + 1:] == b[i + 1:] or a[i:] == b[i + 1:] or a[i + 1:] == b[i:]

def lookalike(host: str):
    if host.endswith((".gov.in", ".bank.in")):
        return None
    if any(host == d or host.endswith("." + d) for ds in OFFICIAL.values() for d in ds):
        return None
    for token in re.split(r"[.-]", host)[:-1]:
        plain = token.translate(str.maketrans("013", "ole")).replace("rn", "m")
        for brand in OFFICIAL:
            if plain == brand or (len(brand) >= 5 or brand == "hdfc") and brand in plain or plain in {brand + w for w in ("bank", "kyc", "secure", "login", "care", "help", "rewards")} or (len(brand) >= 5 and one_edit(token, brand)):
                return brand
    return None
