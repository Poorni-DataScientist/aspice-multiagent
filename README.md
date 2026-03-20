# ⚙️ ASPICE 4.0 Multi-Agent Documentation System

A production-ready **multi-agent AI system** built with Streamlit that automatically generates, verifies, and scores ASPICE 4.0 process documentation using **Groq's free LLM API**.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR AGENT                   │
│         Coordinates the full pipeline + retry logic     │
└────────────┬────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────┐
│      WRITER AGENT        │  Generates structured ASPICE
│  (LLaMA 3.3 70B via     │  process documentation (steps,
│   Groq API)              │  outcomes, roles, BPs, WPs...)
└──────────┬──────────────┘
           │ draft
           ▼
┌─────────────────────────┐
│   VERIFICATION AGENT    │  Validates ASPICE compliance,
│  (LLaMA 3.3 70B via     │  completeness, terminology,
│   Groq API)              │  traceability checks
└──────────┬──────────────┘
           │ report + feedback
           ▼
┌─────────────────────────┐
│   LLM-AS-JUDGE AGENT    │  Scores 6 quality dimensions
│  (LLaMA 3.3 70B via     │  (0-10), produces grade and
│   Groq API)              │  APPROVED/NEEDS_REVISION verdict
└──────────┬──────────────┘
           │ scores
           ▼
    If score < 7.5 AND iterations remaining:
    → Feedback sent back to Writer for revision
    → Pipeline repeats (max 2-3 iterations)
```

---

## 🤖 Agents

| Agent | Role | Output |
|-------|------|--------|
| **Orchestrator** | Coordinates pipeline, manages retry loops | Pipeline results dict |
| **Writer** | Generates full ASPICE process docs from source | Structured JSON with all sections |
| **Verifier** | Validates completeness & ASPICE compliance | Issues list, feedback for writer |
| **Judge** | Scores 6 quality dimensions objectively | Scores, grade (A-F), verdict |

### Documentation Sections Generated
- Purpose & Scope
- Process Outcomes (with IDs)
- Base Practices (BPs with guidance)
- Work Products (inputs/outputs)
- Roles & Responsibilities (RACI)
- Process Steps (detailed)
- Entry & Exit Criteria
- KPIs
- Process Relationships

---

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/aspice-multiagent.git
cd aspice-multiagent
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Get a free Groq API key

1. Go to [console.groq.com](https://console.groq.com)
2. Sign up for free (no credit card required)
3. Navigate to **API Keys** → **Create API Key**
4. Copy the key (starts with `gsk_...`)

> **Groq is free** with generous rate limits. The LLaMA 3.3 70B model is used by default.

### 4. Run the app

```bash
streamlit run app.py
```

### 5. Use the system

1. **Enter your Groq API key** in the sidebar
2. **Upload an ASPICE 4.0 document** (PDF or TXT)
   - The ASPICE 4.0 PAM (Process Assessment Model) works best
   - Any ASPICE reference document will work
3. **Select an ASPICE process** (e.g., SWE.1 — Software Requirements Analysis)
4. **Configure pipeline settings** (max iterations, model)
5. **Click "Run Pipeline"** and watch the agents work!

---

## 📂 Project Structure

```
aspice-multiagent/
├── app.py                          # Streamlit UI (main entry point)
├── requirements.txt
├── README.md
│
├── agents/
│   ├── __init__.py
│   ├── orchestrator.py             # Pipeline coordinator
│   ├── writer.py                   # Documentation writer agent
│   ├── verifier.py                 # Compliance verification agent
│   └── judge.py                    # LLM-as-judge scoring agent
│
└── utils/
    ├── __init__.py
    ├── groq_client.py              # Groq API wrapper with retry logic
    └── document_extractor.py       # PDF/TXT text extraction + process list
```

---

## 🔧 Configuration

| Setting | Description | Default |
|---------|-------------|---------|
| Max Iterations | How many writer→verify→judge cycles | 2 |
| LLM Model | Groq model to use | llama-3.3-70b-versatile |
| Quality Threshold | Score to stop early | 7.5/10 |

---

## 📊 Judge Scoring Dimensions

| Dimension | What's Measured |
|-----------|----------------|
| Completeness | All required sections present |
| ASPICE Compliance | Follows ASPICE 4.0 standards |
| Clarity & Readability | Clear, well-written content |
| Technical Accuracy | Correct technical details |
| Actionability | Practical, implementable steps |
| Traceability | Outcomes linked to practices |

**Grades:** A (9-10) · B (7-8) · C (5-6) · D (3-4) · F (0-2)

---

## 🌐 Supported ASPICE Processes

The system supports all major ASPICE 4.0 processes:

- **System Engineering:** SYS.1 – SYS.5
- **Software Engineering:** SWE.1 – SWE.6
- **Support:** SUP.1, SUP.2, SUP.4, SUP.7, SUP.8, SUP.9, SUP.10
- **Management:** MAN.3, MAN.5, MAN.6
- **Acquisition:** ACQ.4
- **Process Improvement:** PIM.3

---

## 🤝 Contributing

Pull requests are welcome! Please open an issue first to discuss changes.

---

## 📜 License

MIT License — see [LICENSE](LICENSE) for details.
