import csv
import json
import time
from pathlib import Path

from analyzer.pipeline import analyze_message

TESTS = Path("tests/test_messages.csv")
RESULTS = Path("tests/results.json")


def main():
    rows = list(csv.DictReader(TESTS.open(encoding="utf-8")))
    results = []

    for row in rows:
        try:
            predicted = analyze_message(row["message"], "English").get("risk_level", "error")
        except Exception as e:
            predicted = "error"
            print(f"   error on #{row['id']}: {e}")

        flagged = predicted in ("suspicious", "likely_scam")
        correct = flagged if row["label"] == "scam" else (predicted == "safe")
        results.append({"id": row["id"], "label": row["label"], "predicted": predicted, "correct": correct})
        print(f"#{row['id']:>2}  {row['label']:<8} -> {predicted:<12} {'OK' if correct else 'WRONG'}")
        time.sleep(4)  # stay under the free-tier rate limit

    scams = [r for r in results if r["label"] == "scam"]
    genuine = [r for r in results if r["label"] == "genuine"]
    caught = sum(r["predicted"] in ("suspicious", "likely_scam") for r in scams)
    false_alarms = sum(r["predicted"] in ("suspicious", "likely_scam") for r in genuine)
    accuracy = sum(r["correct"] for r in results) / len(results)

    print("\n=== Results ===")
    print(f"Scams caught:     {caught}/{len(scams)}")
    print(f"False alarms:     {false_alarms}/{len(genuine)}")
    print(f"Overall accuracy: {accuracy:.0%}")

    RESULTS.write_text(json.dumps(results, indent=2))
    print(f"Saved details to {RESULTS}")


if __name__ == "__main__":
    main()