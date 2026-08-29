import sys
import json
import pandas as pd
import streamlit as st
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from ai_engine import diagnose, chat_diagnose, detect_category, get_openai_api_key
from rule_checker import run_all_checks

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="NetSage AI — Cisco Network Diagnostics",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# CUSTOM CSS & THEMING
# ============================================================

st.markdown(
    """
<style>
/* Main app styling */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }

.stApp {
    background: #05070a;
    color: #e8edf2;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
}

.block-container {
    max-width: 1450px;
    padding-top: 25px;
    padding-bottom: 50px;
}

/* Header Elements */
.main-title {
    font-size: 38px;
    font-weight: 800;
    letter-spacing: 0.8px;
    background: linear-gradient(135deg, #00d4ff 0%, #00e699 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 4px;
}

.main-subtitle {
    font-size: 16px;
    color: #9ba7b4;
    margin-bottom: 15px;
}

.badge-tag {
    display: inline-block;
    padding: 5px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.5px;
    margin-right: 8px;
    margin-bottom: 6px;
}

.badge-cyan {
    background: rgba(0, 212, 255, 0.12);
    border: 1px solid rgba(0, 212, 255, 0.4);
    color: #00d4ff;
}

.badge-green {
    background: rgba(0, 230, 153, 0.12);
    border: 1px solid rgba(0, 230, 153, 0.4);
    color: #00e699;
}

.badge-amber {
    background: rgba(255, 179, 0, 0.12);
    border: 1px solid rgba(255, 179, 0, 0.4);
    color: #ffb300;
}

/* Card Containers */
.glass-card {
    background: #0b1015;
    border: 1px solid #1e2832;
    border-radius: 14px;
    padding: 20px;
    margin-top: 10px;
    margin-bottom: 18px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.case-card {
    background: #0c1218;
    border: 1px solid #253340;
    border-radius: 12px;
    padding: 18px;
    margin-bottom: 16px;
}

.case-title {
    font-size: 22px;
    font-weight: 750;
    color: #f1f5f8;
}

.case-category {
    color: #8f9ba7;
    font-size: 14px;
    margin-top: 3px;
}

/* Root Cause Display */
.root-card {
    background: linear-gradient(145deg, #0e1722 0%, #0c1117 100%);
    border: 1px solid #00d4ff;
    border-radius: 14px;
    padding: 22px;
    margin-top: 12px;
    margin-bottom: 20px;
    box-shadow: 0 0 25px rgba(0, 212, 255, 0.15);
}

.root-label {
    font-size: 12px;
    font-weight: 800;
    color: #00d4ff;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    margin-bottom: 6px;
}

.root-value {
    font-size: 26px;
    font-weight: 800;
    color: #ffffff;
}

/* Metric KPI Boxes */
.metric-box {
    background: #0b1016;
    border: 1px solid #1f2933;
    border-radius: 12px;
    padding: 16px;
    min-height: 85px;
    text-align: center;
}

.metric-label {
    color: #8996a3;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    font-weight: 700;
}

.metric-value {
    color: #f1f5f8;
    font-size: 22px;
    font-weight: 800;
    margin-top: 5px;
}

/* Match vs Review Cards */
.match-card {
    background: rgba(0, 230, 153, 0.08);
    border: 1px solid rgba(0, 230, 153, 0.4);
    border-radius: 12px;
    padding: 16px;
    margin-top: 12px;
}

.review-card {
    background: rgba(255, 179, 0, 0.08);
    border: 1px solid rgba(255, 179, 0, 0.4);
    border-radius: 12px;
    padding: 16px;
    margin-top: 12px;
}

/* Evidence and Steps */
.evidence-item {
    background: #0e141a;
    border-left: 3px solid #00d4ff;
    padding: 10px 14px;
    margin: 6px 0;
    border-radius: 4px;
    font-size: 14px;
    color: #d1dbe5;
}

.fix-step {
    background: #0e141a;
    border: 1px solid #1f2a35;
    border-radius: 8px;
    padding: 10px 14px;
    margin: 6px 0;
    font-size: 14px;
    color: #e2eaf0;
}

/* Tab & Input Styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid #1e2832;
    padding-bottom: 6px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 700;
    background: #0c1218;
    border: 1px solid #1e2832;
    color: #9ba7b4;
}

.stTabs [aria-selected="true"] {
    background: #141f2b !important;
    border-color: #00d4ff !important;
    color: #00d4ff !important;
}

.stButton > button {
    border-radius: 8px;
    font-weight: 700;
    letter-spacing: 0.5px;
    transition: all 0.2s ease-in-out;
}

/* Chat bubble styling */
.chat-diag-card {
    background: #0d131a;
    border: 1px solid #1e2a36;
    border-radius: 10px;
    padding: 14px;
    margin-top: 10px;
}
</style>
""",
    unsafe_allow_html=True,
)

# ============================================================
# DATA & ASSET LOADING
# ============================================================

EXCEL_FILE = Path(__file__).parent / "Cases Evidence.xlsx"


@st.cache_data
def load_cases():
    if not EXCEL_FILE.exists():
        return pd.DataFrame()
    try:
        data = pd.read_excel(EXCEL_FILE)
        data = data.dropna(axis=1, how="all")
        data = data[[c for c in data.columns if not str(c).lower().startswith("unnamed")]]
        if "case_id" in data.columns:
            data = data[data["case_id"].notna()]
        return data.reset_index(drop=True)
    except Exception as e:
        st.error(f"Error loading Excel cases: {e}")
        return pd.DataFrame()


df = load_cases()


def safe_text(value):
    if pd.isna(value) or value is None:
        return ""
    return str(value).strip()


# ============================================================
# SESSION STATE INITIALIZATION
# ============================================================

if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = [
        {
            "role": "assistant",
            "content": (
                "👋 **Welcome to NetSage AI!** I am your intelligent Cisco Network Troubleshooting Assistant.\n\n"
                "You can:\n"
                "- 💬 **Chat freely** about network problems or CCNA/CCNP questions.\n"
                "- 💻 **Paste Cisco CLI show outputs** (e.g. `show ip interface brief`, `show ip route`, `show vlan brief`).\n"
                "- 🛠️ Use the **Custom Workbench tab** for structured custom problem inputs.\n"
                "- 📊 Explore all **30 benchmark cases** in the **Benchmark Explorer tab**."
            ),
            "diagnosis": None,
        }
    ]

if "custom_symptom" not in st.session_state:
    st.session_state["custom_symptom"] = ""
if "custom_topology" not in st.session_state:
    st.session_state["custom_topology"] = "PC1 -> Switch1 -> Router1"
if "custom_category" not in st.session_state:
    st.session_state["custom_category"] = "Auto-Detect"
if "custom_command" not in st.session_state:
    st.session_state["custom_command"] = "show ip interface brief"
if "custom_evidence" not in st.session_state:
    st.session_state["custom_evidence"] = ""
if "custom_result" not in st.session_state:
    st.session_state["custom_result"] = None

# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.markdown("### 🛡️ NetSage AI Controls")
    
    # Engine Selection
    has_api_key = bool(get_openai_api_key())
    engine_options = ["Local NetSage Expert (100% Offline, Deterministic)"]
    if has_api_key:
        engine_options.append("Live OpenAI Model (GPT-4o Mini)")
    
    selected_engine = st.selectbox(
        "🧠 AI Diagnostic Engine",
        engine_options,
        index=0,
        help="Select between the zero-latency local deterministic engine or the live OpenAI LLM."
    )
    engine_mode = "openai" if "OpenAI" in selected_engine else "local"

    st.divider()

    st.markdown("#### ⚡ System Architecture")
    st.markdown(
        """
        - 🤖 **AI Engine**: Pattern & LLM Reasoning
        - 🐍 **Verification**: Deterministic Rule Checker
        - ⚖️ **Comparison**: Zero-Hallucination Match Engine
        """
    )

    st.markdown("#### 📊 Database Status")
    st.markdown(
        f"""
        - **Benchmark Cases**: `{len(df)} Cases`
        - **Active Rules**: `14 Rules Monitored`
        - **Local Mode**: `Active & Free`
        """
    )

    st.divider()

    # Cisco Quick Command Cheat Sheet
    with st.expander("📖 Cisco Quick Command Reference"):
        st.markdown(
            """
            - `show ip interface brief`
            - `show ip route`
            - `show vlan brief`
            - `show interfaces trunk`
            - `show ip dhcp binding`
            - `show ip ospf neighbor`
            - `show ip nat translations`
            - `show access-lists`
            """
        )

    if st.button("🧹 Clear Chat History", use_container_width=True):
        st.session_state["chat_messages"] = [
            {
                "role": "assistant",
                "content": "👋 Chat history cleared. How can I assist you with your Cisco network?",
                "diagnosis": None,
            }
        ]
        st.rerun()

# ============================================================
# MAIN HEADER
# ============================================================

col_h1, col_h2 = st.columns([3, 1])

with col_h1:
    st.markdown('<div class="main-title">🛡️ NetSage AI</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="main-subtitle">Intelligent Cisco Network Troubleshooting, AI Diagnosis & Deterministic Verification</div>',
        unsafe_allow_html=True,
    )

with col_h2:
    st.markdown(
        """
        <div style="text-align: right; padding-top: 8px;">
            <span class="badge-tag badge-cyan">🤖 AI DIAGNOSIS</span>
            <span class="badge-tag badge-green">🐍 PYTHON VERIFIED</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ============================================================
# NAVIGATION TABS
# ============================================================

tab_chat, tab_custom, tab_benchmark, tab_batch = st.tabs(
    [
        "💬 AI Network Chat",
        "🛠️ Custom Diagnostic Workbench",
        "📊 Benchmark Explorer (30 Cases)",
        "📈 Batch Verification Suite",
    ]
)

# ============================================================
# HELPER: RENDER DIAGNOSIS RESULT CARD
# ============================================================

def render_diagnosis_ui(result, title_prefix="NetSage"):
    ai = result.get("ai", {})
    checker = result.get("rule_checker", {})
    comparison = result.get("comparison", {})
    category = result.get("category", "General")

    root_cause = safe_text(ai.get("root_cause", "Unknown"))
    confidence = ai.get("confidence", 0)
    ai_osi = safe_text(ai.get("osi_layer", "Unknown"))
    ai_concept = safe_text(ai.get("concept", category))
    is_match = comparison.get("agreement", False)
    verification_text = "✓ MATCH (Python Confirmed)" if is_match else "⚠ REVIEW REQUIRED"

    # Root Cause Card
    st.markdown(
        f"""
        <div class="root-card">
            <div class="root-label">🎯 {title_prefix} — Identified Root Cause</div>
            <div class="root-value">{root_cause}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 4 KPI Metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f"""
            <div class="metric-box">
                <div class="metric-label">Confidence</div>
                <div class="metric-value">{confidence}%</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="metric-box">
                <div class="metric-label">OSI Layer</div>
                <div class="metric-value">{ai_osi}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"""
            <div class="metric-box">
                <div class="metric-label">Category / Concept</div>
                <div class="metric-value">{ai_concept}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c4:
        color_val = "#00e699" if is_match else "#ffb300"
        st.markdown(
            f"""
            <div class="metric-box">
                <div class="metric-label">Python Verification</div>
                <div class="metric-value" style="color: {color_val}; font-size: 17px;">{verification_text}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Two Column Breakdown: Evidence & Fix Steps
    col_l, col_r = st.columns(2)

    with col_l:
        st.markdown("#### 🔎 AI Evidence Points")
        ai_evidence = ai.get("evidence", [])
        if isinstance(ai_evidence, list) and ai_evidence:
            for item in ai_evidence:
                st.markdown(f'<div class="evidence-item">✓ {safe_text(item)}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="evidence-item">✓ {safe_text(ai_evidence or "Evidence verified from CLI logs")}</div>', unsafe_allow_html=True)

        st.markdown("#### 💻 Recommended Next Command")
        st.code(safe_text(ai.get("next_command", "show ip interface brief")), language="cisco")

    with col_r:
        st.markdown("#### 🔧 Recommended Cisco Fix Steps")
        fix_steps = ai.get("fix_steps", [])
        if isinstance(fix_steps, list) and fix_steps:
            for i, step in enumerate(fix_steps, 1):
                st.markdown(f'<div class="fix-step"><b>{i}.</b> {safe_text(step)}</div>', unsafe_allow_html=True)
        else:
            st.write(fix_steps or "1. Check link and interface status.\n2. Re-test connectivity.")

    # Python Deterministic Checks
    st.divider()
    st.markdown("#### 🐍 Deterministic Python Rule Verification")
    
    rules = checker.get("results", [])
    for rule in rules:
        r_name = safe_text(rule.get("rule", "Unknown"))
        status = safe_text(rule.get("status", "UNKNOWN"))
        msg = safe_text(rule.get("message", ""))
        
        if status == "CONFIRMED":
            st.success(f"✓ **{r_name}**: {msg}")
        else:
            st.caption(f"○ **{r_name}**: {msg}")

    # Match / Review Card
    if is_match:
        st.markdown(
            """
            <div class="match-card">
                <h4 style="margin:0; color:#00e699;">✅ VERIFICATION MATCH</h4>
                <p style="margin:4px 0 0 0; color:#c1d7c9; font-size:14px;">
                    AI diagnosis is verified and backed by deterministic Python evidence. No human review is required.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="review-card">
                <h4 style="margin:0; color:#ffb300;">⚠️ HUMAN REVIEW RECOMMENDED</h4>
                <p style="margin:4px 0 0 0; color:#ecd8b8; font-size:14px;">
                    AI diagnosis could not be fully confirmed by deterministic Python checks. Please double check with show commands.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ============================================================
# TAB 1: 💬 AI NETWORK CHAT TROUBLESHOOTER
# ============================================================

with tab_chat:
    st.markdown("### 💬 Interactive AI Network Troubleshooter")
    st.caption("Ask questions, describe symptoms, or paste Cisco CLI logs. NetSage AI analyzes context and verifies with deterministic rules.")

    # Quick prompt chips
    st.markdown("**⚡ Quick Diagnostic Prompts:**")
    q_col1, q_col2, q_col3 = st.columns(3)
    
    selected_quick_prompt = None
    with q_col1:
        if st.button("🔌 Interface Administratively Down", key="qp1", use_container_width=True):
            selected_quick_prompt = "GigabitEthernet0/1 is administratively down, line protocol is down. How do I fix it?"
        if st.button("🌐 DHCP Client Getting 0.0.0.0", key="qp2", use_container_width=True):
            selected_quick_prompt = "Client PC is not getting an IP address from DHCP pool, showing 0.0.0.0."
    with q_col2:
        if st.button("🔄 OSPF Neighbor Not Forming", key="qp3", use_container_width=True):
            selected_quick_prompt = "OSPF neighbor state is down and adjacency is not forming between R1 and R2."
        if st.button("🏷️ VLAN Traffic Blocked on Trunk", key="qp4", use_container_width=True):
            selected_quick_prompt = "Trunk port show interfaces trunk shows VLAN 20 is not in the allowed VLAN list."
    with q_col3:
        if st.button("🛡️ NAT Outside Missing", key="qp5", use_container_width=True):
            selected_quick_prompt = "Router NAT translation is failing. The inside interface is configured but outside interface is missing ip nat outside."
        if st.button("🚫 ACL Blocking ICMP Traffic", key="qp6", use_container_width=True):
            selected_quick_prompt = "Host cannot ping server. Access-list contains deny icmp any any."

    # Render Chat History
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state["chat_messages"]:
            with st.chat_message(msg["role"], avatar="🛡️" if msg["role"] == "assistant" else "👤"):
                st.markdown(msg["content"])
                if msg.get("diagnosis"):
                    with st.expander("🔎 View Deep Diagnostic KPI & Python Checks", expanded=False):
                        render_diagnosis_ui(msg["diagnosis"], title_prefix="Chat Diagnosis")

    # Chat Input Handling
    user_input = st.chat_input("Type your network problem or paste Cisco show-command output here...")
    
    # Check if a quick prompt was clicked or user submitted text
    prompt_to_send = selected_quick_prompt or user_input

    if prompt_to_send:
        # Add user message to history
        st.session_state["chat_messages"].append({"role": "user", "content": prompt_to_send, "diagnosis": None})
        
        # Display user message immediately
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt_to_send)

        # Generate Assistant Response
        with st.chat_message("assistant", avatar="🛡️"):
            with st.spinner("NetSage AI is analyzing network context & running deterministic checks..."):
                response_data = chat_diagnose(
                    user_message=prompt_to_send,
                    chat_history=st.session_state["chat_messages"],
                    engine_mode=engine_mode,
                )
                st.markdown(response_data["reply"])
                if response_data.get("diagnosis"):
                    with st.expander("🔎 View Deep Diagnostic KPI & Python Checks", expanded=True):
                        render_diagnosis_ui(response_data["diagnosis"], title_prefix="Chat Diagnosis")

        # Save assistant message to state
        st.session_state["chat_messages"].append({
            "role": "assistant",
            "content": response_data["reply"],
            "diagnosis": response_data.get("diagnosis"),
        })
        st.rerun()


# ============================================================
# TAB 2: 🛠️ CUSTOM DIAGNOSTIC WORKBENCH (USER INPUT MODE)
# ============================================================

with tab_custom:
    st.markdown("### 🛠️ Custom Network Problem Workbench")
    st.caption("Define any custom network issue, paste live Cisco CLI logs, and execute deterministic verification.")

    # Quick Template Loader
    SAMPLE_TEMPLATES = {
        "-- Custom / Empty --": {
            "symptom": "",
            "topology": "PC1 -> Switch1 -> Router1",
            "category": "Auto-Detect",
            "command": "show ip interface brief",
            "evidence": "",
        },
        "⚡ Template: Interface Down": {
            "symptom": "GigabitEthernet0/1 interface cannot transmit packets to the core switch.",
            "topology": "Router0 (Gi0/1) -> Switch0 (Fa0/1)",
            "category": "Interface",
            "command": "show ip interface brief",
            "evidence": """Router# show ip interface brief
Interface                  IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0         192.168.10.1    YES manual up                    up      
GigabitEthernet0/1         192.168.20.1    YES manual administratively down down    
Serial0/0/0                10.0.0.1        YES manual up                    up      """,
        },
        "⚡ Template: Missing Route (Destination Unreachable)": {
            "symptom": "PC1 cannot reach the server subnet 10.20.30.0/24.",
            "topology": "PC1 (192.168.1.10) -> Router1 -> Router2 -> Server (10.20.30.50)",
            "category": "Routing",
            "command": "show ip route",
            "evidence": """Router# show ip route
Gateway of last resort is not set

      192.168.1.0/24 is subnetted, 1 subnets
C        192.168.1.0 is directly connected, GigabitEthernet0/0
      10.0.0.0/30 is subnetted, 1 subnets
C        10.0.0.0 is directly connected, Serial0/0/0
% Network is unreachable for destination 10.20.30.0""",
        },
        "⚡ Template: Missing VLAN on Switch": {
            "symptom": "Accounting department devices on VLAN 30 cannot reach the gateway.",
            "topology": "PC-Acc -> Switch1 (Fa0/5) -> Router1",
            "category": "VLAN",
            "command": "show vlan brief",
            "evidence": """Switch# show vlan brief
VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active    Fa0/1, Fa0/2, Fa0/3, Fa0/4
10   Engineering                      active    Fa0/10, Fa0/11
20   Marketing                        active    Fa0/20
% Required VLAN 30 is missing and does not exist in the VLAN database""",
        },
        "⚡ Template: OSPF Neighbor Failure": {
            "symptom": "OSPF routes from Area 0 are not appearing in the routing table.",
            "topology": "Router1 (Gi0/0) <---> (Gi0/0) Router2",
            "category": "OSPF",
            "command": "show ip ospf neighbor",
            "evidence": """Router1# show ip ospf neighbor
% OSPF neighbor adjacency failure on GigabitEthernet0/0
Neighbor state is DOWN. Area mismatch or MTU mismatch detected.""",
        },
        "⚡ Template: NAT Outside Missing": {
            "symptom": "Internal hosts cannot access public internet via NAT translation.",
            "topology": "LAN (192.168.1.0/24) -> Router1 (Gi0/0 Inside, Gi0/1 Outside) -> ISP",
            "category": "NAT",
            "command": "show ip nat statistics",
            "evidence": """Router1# show ip nat statistics
Total active translations: 0 (0 static, 0 dynamic; 0 extended)
Outside interfaces:
  <None>
Inside interfaces:
  GigabitEthernet0/0
Hits: 0  Misses: 45
% NAT outside configuration is missing on interface GigabitEthernet0/1""",
        },
        "⚡ Template: DHCP IP Acquisition Failure": {
            "symptom": "New workstations cannot obtain an IP address automatically from the router.",
            "topology": "PC0 -> Switch0 -> Router0 (DHCP Server)",
            "category": "DHCP",
            "command": "ipconfig /all",
            "evidence": """C:\> ipconfig /all
FastEthernet0 Connection:
   Connection-specific DNS Suffix..: 
   Physical Address................: 0001.42B3.8A01
   Link-local IPv6 Address.........: fe80::201:42ff:feb3:8a01
   IPv4 Address....................: 0.0.0.0
   Subnet Mask.....................: 0.0.0.0
   Default Gateway.................: 0.0.0.0
   DHCP Server.....................: 0.0.0.0
% Client cannot obtain an IP address. DHCP service unavailable.""",
        },
    }

    selected_template = st.selectbox(
        "⚡ Load Sample Problem Template:",
        list(SAMPLE_TEMPLATES.keys()),
        index=0,
    )

    # Populate state if template selected
    if selected_template != "-- Custom / Empty --":
        tpl = SAMPLE_TEMPLATES[selected_template]
        st.session_state["custom_symptom"] = tpl["symptom"]
        st.session_state["custom_topology"] = tpl["topology"]
        st.session_state["custom_category"] = tpl["category"]
        st.session_state["custom_command"] = tpl["command"]
        st.session_state["custom_evidence"] = tpl["evidence"]

    st.markdown("---")

    # Form layout
    col_w1, col_w2 = st.columns([2, 1])

    with col_w1:
        symptom_input = st.text_area(
            "🔴 Network Problem / Symptom:",
            value=st.session_state["custom_symptom"],
            height=85,
            placeholder="Describe what is failing (e.g. PC cannot ping 192.168.1.1, interface Gi0/1 down, VLAN 20 not reachable)...",
        )

    with col_w2:
        category_options = [
            "Auto-Detect", "Interface", "VLAN", "Trunk", "Routing", "Gateway",
            "DHCP", "DNS", "OSPF", "ACL", "NAT", "Wireless", "General"
        ]
        cat_index = category_options.index(st.session_state["custom_category"]) if st.session_state["custom_category"] in category_options else 0
        category_input = st.selectbox(
            "🏷️ Network Category:",
            category_options,
            index=cat_index,
            help="Choose 'Auto-Detect' to let NetSage classify the fault automatically."
        )

    col_w3, col_w4 = st.columns(2)
    with col_w3:
        topology_input = st.text_input(
            "🌐 Network Topology:",
            value=st.session_state["custom_topology"],
            placeholder="e.g. PC0 -> Switch0 -> Router0",
        )
    with col_w4:
        command_input = st.text_input(
            "💻 Cisco Show Command:",
            value=st.session_state["custom_command"],
            placeholder="e.g. show ip interface brief, show ip route, show vlan brief",
        )

    evidence_input = st.text_area(
        "📡 Cisco Evidence / CLI Output Logs:",
        value=st.session_state["custom_evidence"],
        height=180,
        placeholder="Paste your raw Cisco terminal show-command output or Packet Tracer logs here...",
    )

    col_btn1, col_btn2, col_btn3 = st.columns([2, 1, 1])

    with col_btn1:
        run_custom = st.button("🚀 RUN NETSAGE DIAGNOSIS", type="primary", use_container_width=True)
    with col_btn2:
        send_to_chat = st.button("💬 Send to AI Chat", use_container_width=True)
    with col_btn3:
        if st.button("🧹 Clear Form", use_container_width=True):
            st.session_state["custom_symptom"] = ""
            st.session_state["custom_topology"] = "PC1 -> Switch1 -> Router1"
            st.session_state["custom_category"] = "Auto-Detect"
            st.session_state["custom_command"] = "show ip interface brief"
            st.session_state["custom_evidence"] = ""
            st.session_state["custom_result"] = None
            st.rerun()

    if send_to_chat:
        composed = f"**Custom Problem:** {symptom_input}\n**Topology:** {topology_input}\n**Command:** `{command_input}`\n**Evidence:**\n```\n{evidence_input}\n```"
        st.session_state["chat_messages"].append({"role": "user", "content": composed, "diagnosis": None})
        st.success("✅ Problem loaded into AI Chat! Switch to the **'💬 AI Network Chat'** tab to continue conversation.")

    if run_custom:
        if not symptom_input.strip() and not evidence_input.strip():
            st.warning("⚠️ Please enter a symptom or paste Cisco CLI evidence to diagnose.")
        else:
            with st.spinner("Analyzing custom network evidence with NetSage AI & Python Rules..."):
                try:
                    res = diagnose(
                        symptom=symptom_input,
                        topology=topology_input,
                        evidence=evidence_input,
                        category=category_input if category_input != "Auto-Detect" else "",
                        show_command=command_input,
                        engine_mode=engine_mode,
                    )
                    st.session_state["custom_result"] = res
                except Exception as err:
                    st.error(f"❌ Diagnosis failed: {err}")

    # Display Result
    if st.session_state.get("custom_result"):
        st.markdown("---")
        render_diagnosis_ui(st.session_state["custom_result"], title_prefix="Custom Case")


# ============================================================
# TAB 3: 📊 BENCHMARK CASE EXPLORER (30 CASES + ADVANCED FILTERING)
# ============================================================

with tab_benchmark:
    st.markdown("### 📊 Benchmark Case Explorer")
    st.caption("Browse, filter, and inspect the 30 standardized Cisco CCNA/CCNP network troubleshooting benchmark cases.")

    if df.empty:
        st.warning("⚠️ Cases Evidence.xlsx not found or empty.")
    else:
        # Multi-Criteria Filter Bar
        f_col1, f_col2, f_col3, f_col4 = st.columns([2, 1, 1, 1])

        with f_col1:
            search_query = st.text_input(
                "🔍 Search Cases:",
                placeholder="Search by case number, category, symptom, fault, or command...",
            )

        # Categories
        all_categories = sorted(list(set([safe_text(c) for c in df["category"].dropna() if safe_text(c)])))
        with f_col2:
            filter_categories = st.multiselect("🏷️ Category:", all_categories, default=[])

        # OSI Layers
        all_layers = sorted(list(set([safe_text(c) for c in df.get("osi_layer", pd.Series()).dropna() if safe_text(c)])))
        with f_col3:
            filter_layers = st.multiselect("🧱 OSI Layer:", all_layers, default=[])

        # Severity
        all_severities = sorted(list(set([safe_text(c) for c in df.get("severity", pd.Series()).dropna() if safe_text(c)])))
        with f_col4:
            filter_severities = st.multiselect("⚠️ Severity:", all_severities, default=[])

        # Filter Logic
        filtered_df = df.copy()

        if search_query.strip():
            sq = search_query.strip().lower()
            filtered_df = filtered_df[
                filtered_df.apply(
                    lambda row: any(sq in safe_text(row.get(col, "")).lower() for col in df.columns),
                    axis=1,
                )
            ]

        if filter_categories:
            filtered_df = filtered_df[filtered_df["category"].astype(str).isin(filter_categories)]

        if filter_layers and "osi_layer" in filtered_df.columns:
            filtered_df = filtered_df[filtered_df["osi_layer"].astype(str).isin(filter_layers)]

        if filter_severities and "severity" in filtered_df.columns:
            filtered_df = filtered_df[filtered_df["severity"].astype(str).isin(filter_severities)]

        st.markdown(f"**Showing {len(filtered_df)} of {len(df)} Benchmark Cases**")

        if filtered_df.empty:
            st.info("No matching benchmark cases found for current filter.")
        else:
            case_options = filtered_df["case_id"].tolist()
            selected_case_id = st.selectbox(
                "Select Case to View:",
                case_options,
                format_func=lambda cid: f"Case {int(cid)}: {safe_text(df.loc[df['case_id'] == cid, 'category'].iloc[0])} — {safe_text(df.loc[df['case_id'] == cid, 'expected_fault'].iloc[0])}",
            )

            case_data = df[df["case_id"] == selected_case_id].iloc[0]

            c_cat = safe_text(case_data.get("category"))
            c_symptom = safe_text(case_data.get("symptom"))
            c_topology = safe_text(case_data.get("topology"))
            c_cmd = safe_text(case_data.get("show_command"))
            c_output = safe_text(case_data.get("show_output"))
            c_expected = safe_text(case_data.get("expected_fault"))
            c_layer = safe_text(case_data.get("osi_layer"))
            c_concept = safe_text(case_data.get("concept"))
            c_severity = safe_text(case_data.get("severity"))
            c_next = safe_text(case_data.get("next_command"))
            c_fix_ref = safe_text(case_data.get("fix_steps"))
            c_img = case_data.get("Evidence Images")

            # Case Card Header
            st.markdown(
                f"""
                <div class="case-card">
                    <div class="case-title">Case {int(selected_case_id)}: {c_cat}</div>
                    <div class="case-category">Expected Fault: <b>{c_expected}</b> &nbsp;|&nbsp; OSI Layer: <b>{c_layer}</b> &nbsp;|&nbsp; Severity: <b>{c_severity}</b></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Details
            cd_col1, cd_col2 = st.columns(2)
            with cd_col1:
                st.markdown("#### 🔴 Symptom")
                st.info(c_symptom)
            with cd_col2:
                st.markdown("#### 🌐 Topology")
                st.code(c_topology)

            st.markdown("#### 💻 Cisco Show Command")
            st.code(c_cmd, language="cisco")

            st.markdown("#### 📡 Cisco Show Output Evidence")
            st.code(c_output, language="text")

            # Evidence Image if exists
            if not pd.isna(c_img) and str(c_img).strip():
                img_path = Path(__file__).parent / str(c_img).strip()
                if img_path.exists():
                    st.image(str(img_path), caption=f"Evidence — Case {int(selected_case_id)}", use_container_width=True)

            # Actions
            b_act1, b_act2, b_act3 = st.columns([2, 1, 1])
            with b_act1:
                run_benchmark_case = st.button(f"🔍 RUN DIAGNOSIS ON CASE {int(selected_case_id)}", type="primary", use_container_width=True)
            with b_act2:
                if st.button("📥 Load to Workbench", key=f"wb_{selected_case_id}", use_container_width=True):
                    st.session_state["custom_symptom"] = c_symptom
                    st.session_state["custom_topology"] = c_topology
                    st.session_state["custom_category"] = c_cat
                    st.session_state["custom_command"] = c_cmd
                    st.session_state["custom_evidence"] = c_output
                    st.success("✅ Case loaded into Custom Diagnostic Workbench tab!")
            with b_act3:
                if st.button("💬 Ask in AI Chat", key=f"chat_{selected_case_id}", use_container_width=True):
                    st.session_state["chat_messages"].append({
                        "role": "user",
                        "content": f"Troubleshoot Case {int(selected_case_id)}:\nSymptom: {c_symptom}\nCommand: {c_cmd}\nEvidence:\n```\n{c_output}\n```",
                        "diagnosis": None
                    })
                    st.success("✅ Sent to AI Chat! Switch to the **'💬 AI Network Chat'** tab.")

            if run_benchmark_case:
                with st.spinner(f"Diagnosing Case {int(selected_case_id)}..."):
                    case_res = diagnose(
                        symptom=c_symptom,
                        topology=c_topology,
                        evidence=c_output,
                        category=c_cat,
                        show_command=c_cmd,
                        expected_fault=c_expected,
                        engine_mode=engine_mode,
                    )
                    st.session_state[f"bench_res_{selected_case_id}"] = case_res

            if f"bench_res_{selected_case_id}" in st.session_state:
                st.markdown("---")
                render_diagnosis_ui(st.session_state[f"bench_res_{selected_case_id}"], title_prefix=f"Case {int(selected_case_id)}")


# ============================================================
# TAB 4: 📈 BATCH VERIFICATION SUITE
# ============================================================

with tab_batch:
    st.markdown("### 📈 Batch Test & Deterministic Verification Suite")
    st.caption("Run and validate the full 30-case matrix to benchmark AI diagnosis vs Python deterministic rule checking.")

    if st.button("🚀 RUN ALL 30 VERIFICATION TESTS", type="primary", use_container_width=True):
        if df.empty:
            st.error("No cases available to test.")
        else:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            test_results = []
            matches = 0
            mismatches = 0
            
            total_cases = len(df)

            for idx, (_, row) in enumerate(df.iterrows()):
                cid = row["case_id"]
                cat = safe_text(row.get("category", ""))
                sym = safe_text(row.get("symptom", ""))
                topo = safe_text(row.get("topology", ""))
                cmd = safe_text(row.get("show_command", ""))
                out = safe_text(row.get("show_output", ""))
                exp = safe_text(row.get("expected_fault", ""))

                status_text.text(f"Testing Case {int(cid)} of {total_cases}: {cat}...")
                
                try:
                    res = diagnose(
                        symptom=sym,
                        topology=topo,
                        evidence=out,
                        category=cat,
                        show_command=cmd,
                        expected_fault=exp,
                        engine_mode=engine_mode,
                    )
                    comp = res.get("comparison", {})
                    ai_root = res.get("ai", {}).get("root_cause", "")
                    conf = res.get("ai", {}).get("confidence", 0)
                    is_match = comp.get("agreement", False)

                    if is_match:
                        matches += 1
                        status_str = "MATCH"
                    else:
                        mismatches += 1
                        status_str = "MISMATCH"

                    test_results.append({
                        "Case": int(cid),
                        "Category": cat,
                        "Expected Fault": exp,
                        "AI Diagnosis": ai_root,
                        "Confidence": f"{conf}%",
                        "Python Rule": comp.get("python_rule", "NONE"),
                        "Status": status_str,
                    })
                except Exception as err:
                    mismatches += 1
                    test_results.append({
                        "Case": int(cid),
                        "Category": cat,
                        "Expected Fault": exp,
                        "AI Diagnosis": f"Error: {err}",
                        "Confidence": "0%",
                        "Python Rule": "ERROR",
                        "Status": "ERROR",
                    })

                progress_bar.progress((idx + 1) / total_cases)

            status_text.text("✅ Benchmark execution completed!")
            st.session_state["batch_results"] = test_results
            st.session_state["batch_matches"] = matches
            st.session_state["batch_mismatches"] = mismatches

    if "batch_results" in st.session_state:
        b_res = st.session_state["batch_results"]
        b_matches = st.session_state["batch_matches"]
        b_mismatches = st.session_state["batch_mismatches"]
        total_tested = len(b_res)
        match_rate = (b_matches / total_tested) * 100 if total_tested else 0

        # Summary KPIs
        bk1, bk2, bk3, bk4 = st.columns(4)
        with bk1:
            st.markdown(
                f"""
                <div class="metric-box">
                    <div class="metric-label">Total Cases</div>
                    <div class="metric-value">{total_tested}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with bk2:
            st.markdown(
                f"""
                <div class="metric-box">
                    <div class="metric-label">Verified Matches</div>
                    <div class="metric-value" style="color: #00e699;">{b_matches}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with bk3:
            st.markdown(
                f"""
                <div class="metric-box">
                    <div class="metric-label">Mismatches</div>
                    <div class="metric-value" style="color: {'#ff5555' if b_mismatches > 0 else '#8996a3'};">{b_mismatches}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with bk4:
            st.markdown(
                f"""
                <div class="metric-box">
                    <div class="metric-label">Match Rate</div>
                    <div class="metric-value" style="color: #00d4ff;">{match_rate:.1f}%</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)
        
        # Results Table
        res_df = pd.DataFrame(b_res)
        st.dataframe(res_df, use_container_width=True, hide_index=True)

        # Download Buttons
        d_col1, d_col2 = st.columns(2)
        with d_col1:
            csv_data = res_df.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "📥 Download CSV Test Report",
                data=csv_data,
                file_name="NetSage_Batch_Report.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with d_col2:
            json_data = json.dumps(b_res, indent=2).encode("utf-8")
            st.download_button(
                "📥 Download JSON Test Report",
                data=json_data,
                file_name="NetSage_Batch_Report.json",
                mime="application/json",
                use_container_width=True,
            )
