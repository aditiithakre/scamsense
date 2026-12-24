from analyzer.links import check_links
from analyzer.llm import explain
from analyzer.rules import check_rules, score_to_level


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

    result = explain(message, language, evidence)

    # Safety net: if the checks are very confident it's a scam, never show "safe".
    if level == "likely_scam" and result.get("risk_level") == "safe":
        result["risk_level"] = "suspicious"

    result["all_findings"] = all_findings
    result["evidence"] = evidence
    return result