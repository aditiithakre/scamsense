from analyzer.links import check_links
from analyzer.llm import explain
from analyzer.rules import check_rules, score_to_level

def _rules_only_result(findings: list[dict], level: str) -> dict:
    """Build a verdict from the automatic checks alone, for when Gemini is unavailable."""
    red_flags = [
        {"flag": f["description"], "explanation": f'Found: "{f["matched_text"]}"'}
        for f in findings if f["weight"] > 0
    ]
    return {
        "risk_level": level,
        "summary": "The AI explanation is unavailable right now, so this verdict comes from ScamSense's automatic checks only.",
        "red_flags": red_flags,
        "what_to_do": [
            "Do not click links or share any codes until you are sure.",
            "Contact the company using its official app or phone number.",
        ],
    }

def analyze_message(message: str, language: str) -> dict:
    """Run the automatic checks first, then ask Gemini to explain the evidence."""
    rule_findings = check_rules(message)
    link_result = check_links(message)
    all_findings = rule_findings + link_result["findings"]
    score, level = score_to_level(all_findings)

    evidence = {
        "rule_checks": rule_findings,
        "link_checks": link_result,
        "total_score": score,
        "level_from_checks": level,
    }

    try:
        result = explain(message, language, evidence)
    except Exception:  # every Gemini model failed: fall back to the checks alone
        result = _rules_only_result(all_findings, level)
    # Safety net: if the checks are very confident it's a scam, never show "safe".
    if level == "likely_scam" and result.get("risk_level") == "safe":
        result["risk_level"] = "suspicious"

    result["all_findings"] = all_findings
    result["evidence"] = evidence
    return result