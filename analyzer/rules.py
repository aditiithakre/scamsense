import re

# Each rule: (id, plain-English description, regex pattern, weight)
RULES = [
    ("asks_for_secret", "Asks for an OTP, PIN, CVV or password",
     r"\b(otp|one[\s-]?time[\s-]?password|pin|cvv|password|verification code)\b", 3),
    ("kyc_or_account_update", "Asks you to update KYC or verify your account",
     r"\b(kyc|verify (your )?account|update (your )?(details|account|pan|aadhaar))\b", 2),
    ("urgency_or_threat", "Creates urgency or threatens you",
     r"\b(urgent|immediately|today|within \d+ ?(hours?|hrs?|minutes?|mins?)|blocked|suspended|"
     r"deactivated|last chance|final notice|expires?|expired)\b", 2),
    ("money_or_prize", "Offers money, a prize, cashback or a refund",
     r"\b(won|winner|prize|lottery|reward|cashback|refund|free gift|claim)\b", 2),
    ("payment_request", "Asks you to pay a fee or send money",
     r"\b(pay|payment|fee|charges?|upi|transfer|send money|deposit)\b|₹\s?\d+|\brs\.?\s?\d+|\bkwd\s?\d+", 2),
    ("contact_number", "Asks you to call or WhatsApp a number",
     r"\b(call|whatsapp|contact)\b.{0,30}\+?\d[\d\s-]{8,}\d", 1),
    ("has_link", "Contains a link",
     r"https?://|www\.|\b[a-z0-9-]+\.(com|in|xyz|top|info|net|org|co|link|click)\b", 1),
]


def check_rules(message: str) -> list[dict]:
    """Return every rule the message matches, with the text that triggered it."""
    findings = []
    for rule_id, description, pattern, weight in RULES:
        match = re.search(pattern, message, flags=re.IGNORECASE)
        if match:
            findings.append({
                "rule": rule_id,
                "description": description,
                "matched_text": match.group(0),
                "weight": weight,
            })
    return findings


def score_to_level(findings: list[dict]) -> tuple[int, str]:
    """Add up the weights and turn the score into a rough risk level."""
    score = sum(f["weight"] for f in findings)
    if score >= 6:
        return score, "likely_scam"
    if score >= 3:
        return score, "suspicious"
    return score, "safe"