from analyzer.llm import explain
from analyzer.rules import check_rules, score_to_level


def analyze_message(message: str, language: str) -> dict:
    """Run the automatic checks first, then ask Gemini to explain the evidence."""
    findings = check_rules(message)
    score, rule_level = score_to_level(findings)
    evidence = {
        "rule_checks": {
            "findings": findings,
            "score": score,
            "level_from_rules": rule_level,
        }
    }

    result = explain(message, language, evidence)

    # Safety net: if the rules are very confident it's a scam, never show "safe".
    if rule_level == "likely_scam" and result.get("risk_level") == "safe":
        result["risk_level"] = "suspicious"

    result["evidence"] = evidence
    return result