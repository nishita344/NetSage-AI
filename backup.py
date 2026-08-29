import pandas as pd
import streamlit as st
from pathlib import Path

from ai_engine import diagnose

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(page_title="NetSage AI", page_icon="🛡️", layout="wide")


# ============================================================
# LOAD EXCEL
# ============================================================

EXCEL_FILE = Path(__file__).parent / "Cases Evidence.xlsx"

df = pd.read_excel(EXCEL_FILE)

# Remove empty Excel columns
df = df.dropna(axis=1, how="all")


# ============================================================
# HEADER
# ============================================================

st.title("🛡️ NetSage AI")

st.caption("Intelligent Cisco Network Troubleshooting System")

st.divider()


# ============================================================
# CASE SELECTION
# ============================================================

st.header("📋 Select Network Case")

case_ids = df["case_id"].dropna().tolist()

selected_case = st.selectbox(
    "Choose Case", case_ids, format_func=lambda x: f"Case {int(x)}"
)


# ============================================================
# GET SELECTED CASE
# ============================================================

case = df[df["case_id"] == selected_case].iloc[0]


# ============================================================
# CASE INFORMATION
# ============================================================

st.subheader(f"Case {int(selected_case)} — " f"{case['category']}")


col1, col2 = st.columns(2)


with col1:

    st.markdown("### 🔴 Network Symptom")

    st.info(str(case["symptom"]))


with col2:

    st.markdown("### 🌐 Network Topology")

    st.code(str(case["topology"]))


# ============================================================
# CISCO COMMAND
# ============================================================

st.markdown("### 💻 Cisco Show Command")

st.code(str(case["show_command"]))


# ============================================================
# CISCO OUTPUT
# ============================================================

st.markdown("### 📡 Cisco Evidence")

st.code(str(case["show_output"]))


# ============================================================
# EVIDENCE IMAGES
# ============================================================

st.markdown("### 🖼️ Evidence Images")

image_data = case["Evidence Images"]

if pd.isna(image_data):

    st.warning("No evidence image information available " "for this case.")

else:

    st.write(str(image_data))


# ============================================================
# EXPECTED SOLUTION
# ============================================================

with st.expander("🔐 Reference Information"):

    c1, c2, c3 = st.columns(3)

    with c1:

        st.write("**Expected Fault**")

        st.write(str(case["expected_fault"]))

    with c2:

        st.write("**OSI Layer**")

        st.write(str(case["osi_layer"]))

    with c3:

        st.write("**Concept**")

        st.write(str(case["concept"]))


# ============================================================
# RUN DIAGNOSIS
# ============================================================

st.divider()

if st.button("🔍 RUN NETSAGE DIAGNOSIS", use_container_width=True):

    with st.spinner("Analyzing network evidence..."):

        try:

            result = diagnose(
                str(case["symptom"]), str(case["topology"]), str(case["show_output"])
            )

            st.session_state["result"] = result

        except Exception as error:

            st.error(f"❌ Diagnosis failed: {error}")


# ============================================================
# DISPLAY DIAGNOSIS
# ============================================================

if "result" in st.session_state:

    result = st.session_state["result"]

    ai = result.get("ai", {})

    checker = result.get("rule_checker", {})

    comparison = result.get("comparison", {})

    st.divider()

    st.header("🤖 NetSage AI Diagnosis")

    # --------------------------------------------------------
    # ROOT CAUSE
    # --------------------------------------------------------

    st.subheader("🎯 Root Cause")

    st.success(ai.get("root_cause", "Unknown"))

    # --------------------------------------------------------
    # KPI
    # --------------------------------------------------------

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        st.metric("Confidence", f"{ai.get('confidence', 0)}%")

    with c2:

        st.metric("OSI Layer", ai.get("osi_layer", "Unknown"))

    with c3:

        st.metric("Concept", ai.get("concept", "Unknown"))

    with c4:

        if comparison.get("agreement", False):

            st.metric("Verification", "✅ MATCH")

        else:

            st.metric("Verification", "⚠️ REVIEW")

    # --------------------------------------------------------
    # AI EVIDENCE
    # --------------------------------------------------------

    st.subheader("🔎 AI Evidence")

    ai_evidence = ai.get("evidence", [])

    if isinstance(ai_evidence, list):

        for item in ai_evidence:

            st.write("✓", item)

    else:

        st.write(ai_evidence)

    # --------------------------------------------------------
    # NEXT COMMAND
    # --------------------------------------------------------

    st.subheader("💻 Recommended Next Command")

    st.code(ai.get("next_command", "Not specified"))

    # --------------------------------------------------------
    # FIX STEPS
    # --------------------------------------------------------

    st.subheader("🔧 Recommended Fix")

    fix_steps = ai.get("fix_steps", [])

    for i, step in enumerate(fix_steps, 1):

        st.write(f"**{i}.** {step}")

    # ========================================================
    # PYTHON RULE CHECKER
    # ========================================================

    st.divider()

    st.header("🐍 Deterministic Rule Checker")

    for rule in checker.get("results", []):

        if rule.get("status") == "CONFIRMED":

            st.success(f"✅ {rule['rule']} — " f"{rule['message']}")

        else:

            st.write(f"○ {rule['rule']} — " f"{rule['message']}")

    # ========================================================
    # AI VS PYTHON
    # ========================================================

    st.divider()

    st.header("🔎 AI vs Python Verification")

    if comparison.get("agreement", False):

        st.success("✅ MATCH — AI diagnosis is " "supported by deterministic evidence.")

        st.info("Human Review Required: NO")

    else:

        st.warning("⚠️ MISMATCH — Human review required.")

    # ========================================================
    # DEVELOPER JSON
    # ========================================================

    with st.expander("🔧 Developer View — JSON"):

        st.json(result)
