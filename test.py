import sys
import json
import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from ai_engine import diagnose

# ============================================================
# EXCEL FILE
# ============================================================

EXCEL_FILE = "Cases Evidence.xlsx"


# ============================================================
# LOAD CASES
# ============================================================


def load_cases():

    df = pd.read_excel(EXCEL_FILE)

    df = df.dropna(axis=1, how="all")

    return df


# ============================================================
# SAFE VALUE
# ============================================================


def safe_value(value):

    if pd.isna(value):
        return ""

    return str(value)


# ============================================================
# TEST ALL CASES
# ============================================================


def test_all_cases():

    df = load_cases()

    print("\n")
    print("=" * 75)
    print("                 NETSAGE AI — 30 CASE TEST")
    print("=" * 75)

    total = len(df)
    matches = 0
    mismatches = 0

    results = []

    for index, case in df.iterrows():

        case_id = safe_value(case.get("case_id", index + 1))

        symptom = safe_value(case.get("symptom", ""))

        topology = safe_value(case.get("topology", ""))

        evidence = safe_value(case.get("show_output", ""))

        print("\n")
        print("-" * 75)

        print(f"CASE {case_id}")

        print("Category:", safe_value(case.get("category", "")))

        print("Expected Fault:", safe_value(case.get("expected_fault", "")))

        print("Running diagnosis...")

        try:

            result = diagnose(symptom, topology, evidence)

            ai = result.get("ai", {})

            comparison = result.get("comparison", {})

            match = comparison.get("agreement", False)

            if match:

                matches += 1

                print("✅ AI vs Python: MATCH")

            else:

                mismatches += 1

                print("⚠️ AI vs Python: MISMATCH")

            print("Mode:", result.get("mode", "UNKNOWN"))

            print("AI Root Cause:", ai.get("root_cause", "Unknown"))

            print("Confidence:", ai.get("confidence", 0), "%")

            results.append(
                {
                    "case_id": case_id,
                    "category": safe_value(case.get("category", "")),
                    "expected_fault": safe_value(case.get("expected_fault", "")),
                    "ai_root_cause": ai.get("root_cause", ""),
                    "confidence": ai.get("confidence", 0),
                    "mode": result.get("mode", ""),
                    "match": match,
                }
            )

        except Exception as error:

            mismatches += 1

            print("❌ ERROR:", error)

    # ========================================================
    # SUMMARY
    # ========================================================

    print("\n")
    print("=" * 75)
    print("                    TEST SUMMARY")
    print("=" * 75)

    print("Total Cases:", total)

    print("MATCH:", matches)

    print("MISMATCH:", mismatches)

    if total > 0:

        accuracy = (matches / total) * 100

        print(f"Verification Match Rate: " f"{accuracy:.2f}%")

    # ========================================================
    # SAVE REPORT
    # ========================================================

    report = pd.DataFrame(results)

    report.to_csv("netsage_test_results.csv", index=False)

    print("\nReport saved as:")

    print("netsage_test_results.csv")

    # ========================================================
    # JSON
    # ========================================================

    with open("netsage_test_results.json", "w", encoding="utf-8") as file:

        json.dump(results, file, indent=4)

    print("JSON report saved as:")

    print("netsage_test_results.json")


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    test_all_cases()
