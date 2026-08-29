import sys
import pandas as pd
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from ai_engine import diagnose

# ============================================================
# FILE
# ============================================================

BASE_DIR = Path(__file__).parent

EXCEL_FILE = BASE_DIR / "Cases Evidence.xlsx"

REPORT_FILE = BASE_DIR / "NetSage_Test_Report.csv"


# ============================================================
# LOAD EXCEL
# ============================================================

print("=" * 75)
print("                    NETSAGE AI")
print("                 30-CASE TEST SYSTEM")
print("=" * 75)

print("\nExcel file:", EXCEL_FILE)

if not EXCEL_FILE.exists():
    print("\n❌ ERROR")
    print("Cases Evidence.xlsx was not found.")
    print("Put it in the same folder as this file.")
    raise SystemExit


df = pd.read_excel(EXCEL_FILE)

# Remove empty columns
df = df.dropna(axis=1, how="all")

# Remove unnamed columns
df = df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed")]

# Clean names
df.columns = df.columns.astype(str).str.strip()


print("Total cases found:", len(df))


# ============================================================
# REQUIRED COLUMNS
# ============================================================

required = [
    "case_id",
    "category",
    "symptom",
    "topology",
    "show_command",
    "show_output",
    "expected_fault",
]

missing = [col for col in required if col not in df.columns]

if missing:

    print("\n❌ Missing columns:")

    for col in missing:
        print(" -", col)

    raise SystemExit


# ============================================================
# RESULTS
# ============================================================

results = []

match_count = 0
mismatch_count = 0
error_count = 0


# ============================================================
# TEST EVERY CASE
# ============================================================

for _, row in df.iterrows():

    case_id = row["case_id"]

    category = str(row.get("category", ""))

    symptom = str(row.get("symptom", ""))

    topology = str(row.get("topology", ""))

    show_command = str(row.get("show_command", ""))

    show_output = str(row.get("show_output", ""))

    expected_fault = str(row.get("expected_fault", ""))

    print("\n" + "-" * 75)

    print(f"CASE {int(case_id)}")

    print("Category       :", category)

    print("Expected Fault :", expected_fault)

    try:

        result = diagnose(
            symptom=symptom,
            topology=topology,
            evidence=show_output,
            category=category,
            show_command=show_command,
            expected_fault=expected_fault,
        )

        ai = result["ai"]

        comparison = result["comparison"]

        ai_root = ai["root_cause"]

        confidence = ai["confidence"]

        python_rule = comparison.get("python_rule", "NONE")

        expected_rule = comparison.get("expected_rule", expected_fault)

        agreement = comparison.get("agreement", False)

        if agreement:

            status = "MATCH"

            match_count += 1

            print("✅ AI vs Python : MATCH")

        else:

            status = "MISMATCH"

            mismatch_count += 1

            print("⚠️ AI vs Python : MISMATCH")

        print("AI Diagnosis   :", ai_root)

        print("Confidence     :", f"{confidence}%")

        print("Python Rule    :", python_rule)

        print("Expected Rule  :", expected_rule)

        results.append(
            {
                "case_id": case_id,
                "category": category,
                "expected_fault": expected_fault,
                "expected_rule": expected_rule,
                "ai_root_cause": ai_root,
                "confidence": confidence,
                "python_rule": python_rule,
                "ai_vs_python": status,
            }
        )

    except Exception as error:

        error_count += 1

        print("❌ ERROR:", error)

        results.append(
            {
                "case_id": case_id,
                "category": category,
                "expected_fault": expected_fault,
                "expected_rule": "",
                "ai_root_cause": "",
                "confidence": 0,
                "python_rule": "",
                "ai_vs_python": "ERROR",
            }
        )


# ============================================================
# DATAFRAME
# ============================================================

report_df = pd.DataFrame(results)


# ============================================================
# SAVE REPORT
# ============================================================

report_df.to_csv(REPORT_FILE, index=False, encoding="utf-8-sig")


# ============================================================
# SUMMARY
# ============================================================

total = len(df)

match_rate = (match_count / total) * 100 if total else 0


print("\n")
print("=" * 75)
print("                         SUMMARY")
print("=" * 75)

print(f"\nTotal Cases : {total}")

print(f"✅ MATCH     : {match_count}")

print(f"⚠️ MISMATCH  : {mismatch_count}")

print(f"❌ ERROR     : {error_count}")

print(f"📊 Match Rate: {match_rate:.1f}%")

print("\n")
print("=" * 75)
print("                    CASE-BY-CASE RESULTS")
print("=" * 75)

print(report_df.to_string(index=False))


# ============================================================
# MISMATCH CASES
# ============================================================

mismatches = report_df[report_df["ai_vs_python"] == "MISMATCH"]


if not mismatches.empty:

    print("\n")
    print("=" * 75)
    print("                    ⚠️ MISMATCH CASES")
    print("=" * 75)

    for _, row in mismatches.iterrows():

        print(f"\nCase {int(row['case_id'])}")

        print("Expected :", row["expected_fault"])

        print("AI       :", row["ai_root_cause"])

        print("Python   :", row["python_rule"])

        print("-" * 50)


# ============================================================
# REPORT LOCATION
# ============================================================

print("\n")
print("=" * 75)

print("📁 Report saved:")

print(REPORT_FILE)

print("=" * 75)

print("\n")
print("=" * 75)

if mismatch_count == 0 and error_count == 0:

    print("🎉 ALL CASES PASSED")

else:

    print(f"⚠️ TESTING COMPLETE")

    print(f"{match_count} cases matched, " f"{mismatch_count} cases need review.")

print("=" * 75)
