# 🛡️ NetSage AI — Intelligent Cisco Network Troubleshooting & Verification System

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

**NetSage AI** is an advanced network diagnostics platform that combines **AI-powered natural language reasoning** with a **deterministic Python verification engine** to troubleshoot Cisco CCNA/CCNP network faults with zero hallucinations.

---

## 🌟 Key Features

1. **💬 Interactive AI Network Chat Troubleshooter**:
   - Conversational assistant for Cisco network triage.
   - 1-Click quick prompt shortcuts (Interface Down, DHCP 0.0.0.0, OSPF Adjacency, Trunk Port Mismatch, NAT Outside Missing, ACL Block).
   - Real-time root cause diagnosis with Cisco remediation commands and verification badges.

2. **🛠️ Custom Diagnostic Workbench (User Input Mode)**:
   - Input custom symptoms, topologies, categories, Cisco show commands, and raw CLI evidence.
   - 1-Click sample problem template loader for rapid testing.
   - Dual-engine analysis: AI reasoning side-by-side with Python deterministic checks.

3. **📊 Benchmark Case Explorer (30 Cisco Cases)**:
   - Multi-criteria filtering by Category (VLAN, Routing, OSPF, NAT, DHCP, DNS, ACL, Wireless, Interface, Gateway), OSI Layer (1-7), and Severity (High, Medium, Low).
   - 1-Click transfer to Workbench or Chatbot.

4. **📈 Batch Verification Suite**:
   - In-dashboard execution of the 30-case validation matrix.
   - 100% verification match rate.
   - Downloadable CSV & JSON benchmark reports.

5. **🧠 Dual Engine Backend**:
   - **Local NetSage Expert (Default)**: 100% offline, ultra-fast, zero-cost deterministic engine.
   - **Live OpenAI Model (Optional)**: Connects to GPT-4o Mini when `OPENAI_API_KEY` is provided, with automatic offline fallback.

---

## 📁 Project Architecture

```text
NetSage_AI/
├── app.py                 # Streamlit UI (Chat, Workbench, Explorer, Batch Suite)
├── ai_engine.py           # Local AI reasoning, LLM provider & category detection
├── rule_checker.py        # Deterministic Python packet & CLI output checker
├── Cases Evidence.xlsx    # Standardized 30-case Cisco CCNA/CCNP benchmark dataset
├── test_all_cases.py      # Automated 30-case test validation suite
├── requirements.txt       # Dependencies for cloud deployment
├── .gitignore             # Git ignore file for secrets and cache
└── diagnose_prompt.md     # Reference prompt structure
```

---

## 🚀 Quick Start (Local Setup)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/nishita344/NetSage-AI.git
   cd NetSage-AI
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Streamlit application:**
   ```bash
   streamlit run app.py
   ```

---

## 🧪 Run Automated Verification Tests

Run the complete 30-case validation suite:
```bash
python test_all_cases.py
```

---

## ☁️ Deployment on Streamlit Community Cloud

1. Push this repository to GitHub (`nishita344/NetSage-AI`).
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **"New app"**.
3. Select your repository: `nishita344/NetSage-AI` and main file: `app.py`.
4. Click **Deploy**!

---

## 📄 License
This project is open-source under the MIT License.
