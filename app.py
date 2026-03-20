"""
ASPICE 4.0 Multi-Agent Documentation System
Streamlit UI - Conversational Chat Interface
"""

import json
import streamlit as st

from utils.groq_client import GroqClient
from utils.document_extractor import extract_document_text
from agents.orchestrator import OrchestratorAgent


# ─── Page Config ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="ASPICE 4.0 Multi-Agent System",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');

    :root {
        --bg: #0d1117;
        --surface: #161b22;
        --border: #30363d;
        --accent: #58a6ff;
        --accent2: #3fb950;
        --accent3: #f78166;
        --accent4: #d2a8ff;
        --text: #e6edf3;
        --muted: #8b949e;
    }

    html, body, .stApp {
        background: var(--bg) !important;
        font-family: 'IBM Plex Sans', sans-serif;
        color: var(--text);
    }

    /* ── Sidebar ── */
    div[data-testid="stSidebar"] {
        background: var(--surface) !important;
        border-right: 1px solid var(--border);
    }

    /* ── Header ── */
    .main-header {
        background: linear-gradient(135deg, #0d1117 0%, #161b22 50%, #0d1117 100%);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem 2rem;
        margin-bottom: 1rem;
        text-align: center;
        position: relative;
        overflow: hidden;
    }
    .main-header::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 2px;
        background: linear-gradient(90deg, transparent, #58a6ff, #3fb950, #d2a8ff, transparent);
    }
    .main-header h1 {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 1.6rem;
        color: var(--accent);
        margin: 0;
    }
    .main-header p {
        color: var(--muted);
        font-size: 0.82rem;
        margin: 0.4rem 0 0;
        font-family: 'IBM Plex Mono', monospace;
    }

    /* ── Chat bubbles ── */
    .chat-wrap {
        display: flex;
        flex-direction: column;
        gap: 1rem;
        padding: 0.5rem 0 1rem;
    }

    .bubble-user {
        align-self: flex-end;
        background: #1c2e4a;
        border: 1px solid #2d4a6e;
        border-radius: 14px 14px 4px 14px;
        padding: 0.75rem 1rem;
        max-width: 72%;
        font-size: 0.92rem;
        color: #cce0ff;
    }

    .bubble-assistant {
        align-self: flex-start;
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 4px 14px 14px 14px;
        padding: 0.75rem 1rem;
        max-width: 88%;
        font-size: 0.9rem;
        color: var(--text);
    }

    .bubble-system {
        align-self: center;
        background: transparent;
        border: 1px dashed var(--border);
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-size: 0.78rem;
        color: var(--muted);
        font-family: 'IBM Plex Mono', monospace;
        max-width: 60%;
        text-align: center;
    }

    .bubble-label {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.68rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 0.35rem;
    }

    .label-user      { color: #79b8ff; }
    .label-assistant { color: #3fb950; }
    .label-agent     { color: #d2a8ff; }

    /* ── Agent status pills ── */
    .agent-pills {
        display: flex;
        gap: 0.5rem;
        flex-wrap: wrap;
        margin: 0.4rem 0;
    }
    .pill {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.7rem;
        padding: 3px 10px;
        border-radius: 20px;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    .pill-idle    { background: #21262d; color: #8b949e; border: 1px solid #30363d; }
    .pill-running { background: #1c2e4a; color: #58a6ff; border: 1px solid #58a6ff;
                    animation: pulse 1s infinite; }
    .pill-done    { background: #0f2b0f; color: #3fb950; border: 1px solid #3fb950; }

    @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.6} }

    /* ── Log box ── */
    .log-box {
        background: #0d1117;
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 0.8rem 1rem;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.75rem;
        max-height: 200px;
        overflow-y: auto;
    }
    .log-orch  { color: #58a6ff; }
    .log-write { color: #3fb950; }
    .log-verif { color: #ffc107; }
    .log-judge { color: #d2a8ff; }

    /* ── Scores ── */
    .score-row { display: flex; align-items: center; gap: 0.75rem; margin: 0.4rem 0; }
    .score-dim {
        font-size: 0.8rem;
        color: var(--muted);
        width: 180px;
        flex-shrink: 0;
        text-transform: capitalize;
    }
    .score-bar-wrap {
        flex: 1;
        background: #21262d;
        border-radius: 4px;
        height: 8px;
        overflow: hidden;
    }
    .score-bar { height: 100%; border-radius: 4px; transition: width 0.5s; }
    .score-num {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.8rem;
        font-weight: 600;
        width: 30px;
        text-align: right;
    }

    /* ── Buttons ── */
    .stButton > button {
        background: var(--accent);
        color: #0d1117;
        border: none;
        border-radius: 6px;
        font-family: 'IBM Plex Mono', monospace;
        font-weight: 600;
        font-size: 0.85rem;
        padding: 0.5rem 1.2rem;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background: #79b8ff;
        box-shadow: 0 4px 12px rgba(88,166,255,0.3);
    }

    /* ── Section header ── */
    .sec-hdr {
        font-family: 'IBM Plex Mono', monospace;
        color: var(--accent);
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 2px;
        border-bottom: 1px solid var(--border);
        padding-bottom: 0.4rem;
        margin: 0.9rem 0 0.6rem;
    }

    /* ── Metric box ── */
    .metric-box {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 0.9rem;
        text-align: center;
    }
    .metric-val { font-family:'IBM Plex Mono',monospace; font-size:1.8rem; font-weight:700; }
    .metric-lbl { font-size:0.68rem; color:var(--muted); text-transform:uppercase; letter-spacing:1px; margin-top:2px; }

    .stTabs [data-baseweb="tab"] { font-family:'IBM Plex Mono',monospace; font-size:0.78rem; color:var(--muted); }
    .stTabs [aria-selected="true"] { color: var(--accent) !important; }
    .stExpander { border: 1px solid var(--border) !important; border-radius:8px !important; }
    div[data-testid="stChatInput"] textarea { background:#161b22 !important; color:var(--text) !important; border:1px solid var(--border) !important; }
</style>
""", unsafe_allow_html=True)


# ─── Session State Init ───────────────────────────────────────────────────────

def init_state():
    defaults = {
        "messages": [],          # list of {role, content, results, logs}
        "aspice_doc_text": None,
        "api_key": "",
        "model": "llama-3.3-70b-versatile",
        "max_iterations": 2,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ─── Sidebar ─────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### ⚙️ Configuration")

    api_key = st.text_input(
        "Groq API Key",
        type="password",
        placeholder="gsk_...",
        value=st.session_state["api_key"],
        help="Get your free key at console.groq.com",
    )
    if api_key:
        st.session_state["api_key"] = api_key

    st.markdown("---")
    st.markdown("### 📄 ASPICE 4.0 Document")

    uploaded_file = st.file_uploader(
        "Upload your ASPICE document",
        type=["pdf", "txt", "md"],
        help="Upload the ASPICE 4.0 PAM or any ASPICE reference document (PDF or TXT)",
    )

    if uploaded_file:
        with st.spinner("Extracting text..."):
            try:
                doc_text = extract_document_text(uploaded_file)
                st.session_state["aspice_doc_text"] = doc_text
                st.success(f"✅ {uploaded_file.name}  \n{len(doc_text):,} chars extracted")
            except Exception as e:
                st.error(f"❌ {e}")

    if st.session_state["aspice_doc_text"]:
        st.caption(f"📎 Document loaded — {len(st.session_state['aspice_doc_text']):,} characters")

    st.markdown("---")
    st.markdown("### 🔧 Pipeline Settings")

    st.session_state["max_iterations"] = st.slider(
        "Max Iterations", 1, 3, st.session_state["max_iterations"],
        help="How many write→verify→judge cycles to allow"
    )
    st.session_state["model"] = st.selectbox(
        "LLM Model",
        ["llama-3.3-70b-versatile", "llama-3.1-70b-versatile", "mixtral-8x7b-32768"],
        index=0,
    )

    st.markdown("---")
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()


# ─── Header ──────────────────────────────────────────────────────────────────

st.markdown("""
<div class="main-header">
    <h1>⚙ ASPICE 4.0 Multi-Agent System</h1>
    <p>Writer · Verifier · LLM Judge · Orchestrator — Powered by Groq + LLaMA 3.3</p>
</div>
""", unsafe_allow_html=True)


# ─── Result Renderers ─────────────────────────────────────────────────────────

def render_scores_inline(judge: dict):
    scores = judge.get("scores", {})
    avg = judge.get("average_score", 0)
    grade = judge.get("grade", "—")
    verdict = judge.get("verdict", "—")
    verdict_color = {"APPROVED": "#3fb950", "NEEDS_REVISION": "#ffc107", "REJECTED": "#f78166"}.get(verdict, "#8b949e")

    st.markdown(f"""
    <div style="display:flex; gap:1rem; margin-bottom:0.8rem; flex-wrap:wrap;">
      <div class="metric-box" style="flex:1; min-width:80px;">
        <div class="metric-val" style="color:{'#3fb950' if avg>=7.5 else '#ffc107' if avg>=5 else '#f78166'}">{avg:.1f}</div>
        <div class="metric-lbl">Avg Score</div>
      </div>
      <div class="metric-box" style="flex:1; min-width:80px;">
        <div class="metric-val" style="color:#58a6ff">{grade}</div>
        <div class="metric-lbl">Grade</div>
      </div>
      <div class="metric-box" style="flex:2; min-width:120px;">
        <div class="metric-val" style="font-size:1rem; color:{verdict_color}; margin-top:0.3rem">{verdict}</div>
        <div class="metric-lbl">Verdict</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if scores:
        st.markdown('<div class="sec-hdr">Judge Scores</div>', unsafe_allow_html=True)
        for dim, data in scores.items():
            if isinstance(data, dict):
                s = data.get("score", 0)
                bar_color = "#3fb950" if s >= 7.5 else "#ffc107" if s >= 5 else "#f78166"
                label = dim.replace("_", " ")
                st.markdown(f"""
                <div class="score-row">
                  <div class="score-dim">{label}</div>
                  <div class="score-bar-wrap">
                    <div class="score-bar" style="width:{s*10}%; background:{bar_color}"></div>
                  </div>
                  <div class="score-num" style="color:{bar_color}">{s}</div>
                </div>
                """, unsafe_allow_html=True)

    if judge.get("judge_summary"):
        st.caption(judge["judge_summary"])


def render_documentation(doc: dict):
    if not doc:
        return

    pid = doc.get("process_id", "")
    pname = doc.get("process_name", "")
    st.markdown(f"### {pid} — {pname}" if pid and pid != "N/A" else f"### {pname}")

    if doc.get("parse_error"):
        st.warning(doc["parse_error"])
        st.text_area("Raw Output", doc.get("raw_output", ""), height=300)
        return

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="sec-hdr">Purpose</div>', unsafe_allow_html=True)
        st.write(doc.get("purpose", "—"))
    with col2:
        st.markdown('<div class="sec-hdr">Scope</div>', unsafe_allow_html=True)
        st.write(doc.get("scope", "—"))

    outcomes = doc.get("process_outcomes", [])
    if outcomes:
        st.markdown('<div class="sec-hdr">Process Outcomes</div>', unsafe_allow_html=True)
        for o in outcomes:
            st.markdown(f"- **{o.get('outcome_id', '')}**: {o.get('description', '')}")

    bps = doc.get("base_practices", [])
    if bps:
        st.markdown('<div class="sec-hdr">Base Practices</div>', unsafe_allow_html=True)
        for bp in bps:
            with st.expander(f"**{bp.get('bp_id', '')}** — {bp.get('title', '')}"):
                st.write(bp.get("description", ""))
                if bp.get("guidance"):
                    st.info(f"💡 {bp['guidance']}")

    steps = doc.get("process_steps", [])
    if steps:
        st.markdown('<div class="sec-hdr">Process Steps</div>', unsafe_allow_html=True)
        for step in steps:
            with st.expander(f"Step {step.get('step_number','')} — {step.get('title','')}"):
                st.write(step.get("description", ""))
                c1, c2 = st.columns(2)
                with c1:
                    if step.get("inputs"):
                        st.markdown("**Inputs:**")
                        for i in step["inputs"]: st.markdown(f"  - {i}")
                with c2:
                    if step.get("outputs"):
                        st.markdown("**Outputs:**")
                        for o in step["outputs"]: st.markdown(f"  - {o}")
                if step.get("responsible_role"):
                    st.markdown(f"**👤 Responsible:** {step['responsible_role']}")

    roles = doc.get("roles_responsible", [])
    if roles:
        st.markdown('<div class="sec-hdr">Roles & Responsibilities (RACI)</div>', unsafe_allow_html=True)
        import pandas as pd
        st.dataframe(pd.DataFrame(roles), use_container_width=True, hide_index=True)

    wps = doc.get("work_products", [])
    if wps:
        st.markdown('<div class="sec-hdr">Work Products</div>', unsafe_allow_html=True)
        import pandas as pd
        st.dataframe(pd.DataFrame(wps), use_container_width=True, hide_index=True)

    col1, col2 = st.columns(2)
    with col1:
        entry = doc.get("entry_criteria", [])
        if entry:
            st.markdown('<div class="sec-hdr">Entry Criteria</div>', unsafe_allow_html=True)
            for e in entry: st.markdown(f"- {e}")
    with col2:
        exit_c = doc.get("exit_criteria", [])
        if exit_c:
            st.markdown('<div class="sec-hdr">Exit Criteria</div>', unsafe_allow_html=True)
            for e in exit_c: st.markdown(f"- {e}")

    kpis = doc.get("kpis", [])
    if kpis:
        st.markdown('<div class="sec-hdr">KPIs</div>', unsafe_allow_html=True)
        import pandas as pd
        st.dataframe(pd.DataFrame(kpis), use_container_width=True, hide_index=True)


def render_verification_inline(verif: dict):
    quality = verif.get("overall_quality", "UNKNOWN")
    color = {"PASS": "#3fb950", "PARTIAL": "#ffc107", "FAIL": "#f78166"}.get(quality, "#8b949e")
    st.markdown(f'<span style="color:{color}; font-weight:700; font-family:\'IBM Plex Mono\',monospace;">● {quality}</span>', unsafe_allow_html=True)

    checks = verif.get("completeness_checks", {})
    if checks:
        cols = st.columns(4)
        for i, (k, v) in enumerate(checks.items()):
            with cols[i % 4]:
                label = k.replace("_", " ").replace("has ", "").title()
                st.markdown(f"{'✅' if v else '❌'} {label}")

    issues = verif.get("issues_found", [])
    if issues:
        critical = [x for x in issues if x.get("severity") == "CRITICAL"]
        major    = [x for x in issues if x.get("severity") == "MAJOR"]
        if critical or major:
            st.markdown('<div class="sec-hdr">Issues</div>', unsafe_allow_html=True)
            for issue in (critical + major):
                sev = issue.get("severity", "")
                icon = "🔴" if sev == "CRITICAL" else "🟠"
                with st.expander(f"{icon} [{sev}] {issue.get('issue','')[:70]}"):
                    st.write(issue.get("issue", ""))
                    if issue.get("recommendation"):
                        st.success(f"💡 {issue['recommendation']}")

    if verif.get("summary"):
        st.caption(verif["summary"])


def render_pipeline_logs(logs: list):
    color_map = {"orchestrator": "log-orch", "writer": "log-write", "verifier": "log-verif", "judge": "log-judge"}
    html = '<div class="log-box">'
    for stage, msg in logs[-50:]:
        cls = color_map.get(stage, "")
        clean_msg = msg.replace("**", "")
        html += f'<div class="{cls}">[{stage.upper()[:4]}] {clean_msg}</div>'
    html += "</div>"
    return html


def render_full_result(result_entry: dict):
    """Render a complete pipeline result inside a chat bubble."""
    results = result_entry.get("results")
    logs = result_entry.get("logs", [])
    topic = result_entry.get("topic", "")

    if not results:
        st.error("Pipeline returned no results.")
        return

    final = results.get("final_output", {})
    judge = results.get("judge_scores", {})
    verif = results.get("verification_report", {})
    n_iter = len(results.get("iterations", []))

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 Documentation", "⚖️ Judge", "🔍 Verification", "📡 Logs", "📦 JSON"
    ])

    with tab1:
        render_documentation(final)

    with tab2:
        render_scores_inline(judge)

    with tab3:
        render_verification_inline(verif)

    with tab4:
        st.markdown(f"**{n_iter} iteration(s) completed**")
        if logs:
            st.markdown(render_pipeline_logs(logs), unsafe_allow_html=True)

    with tab5:
        st.json(results)


# ─── Chat History Renderer ────────────────────────────────────────────────────

def render_chat_history():
    for msg in st.session_state["messages"]:
        role = msg["role"]
        content = msg["content"]

        if role == "user":
            st.markdown(f"""
            <div class="bubble-user">
              <div class="bubble-label label-user">You</div>
              {content}
            </div>
            """, unsafe_allow_html=True)

        elif role == "assistant" and msg.get("type") == "text":
            st.markdown(f"""
            <div class="bubble-assistant">
              <div class="bubble-label label-assistant">Assistant</div>
              {content}
            </div>
            """, unsafe_allow_html=True)

        elif role == "assistant" and msg.get("type") == "result":
            st.markdown(f"""
            <div class="bubble-assistant" style="max-width:100%">
              <div class="bubble-label label-agent">⚙️ Pipeline Result — {msg.get('topic','')}</div>
            """, unsafe_allow_html=True)
            render_full_result(msg)
            st.markdown("</div>", unsafe_allow_html=True)

        elif role == "system":
            st.markdown(f'<div class="bubble-system">{content}</div>', unsafe_allow_html=True)


# ─── Welcome message ─────────────────────────────────────────────────────────

if not st.session_state["messages"]:
    st.session_state["messages"].append({
        "role": "assistant",
        "type": "text",
        "content": (
            "👋 Hello! I'm your <strong>ASPICE 4.0 documentation assistant</strong>.<br><br>"
            "Upload your ASPICE document in the sidebar, then just tell me which process or topic "
            "you'd like me to document — for example:<br>"
            "<em>\"Write process steps for Software Requirements Analysis\"</em><br>"
            "<em>\"Generate documentation for Configuration Management\"</em><br>"
            "<em>\"Document the SWE.3 process\"</em><br><br>"
            "The multi-agent pipeline (Writer → Verifier → Judge) will take care of the rest!"
        ),
    })


# ─── Render existing messages ─────────────────────────────────────────────────

render_chat_history()


# ─── Chat Input ───────────────────────────────────────────────────────────────

user_input = st.chat_input("Ask me to document any ASPICE process or topic...")

if user_input:
    # Validate prerequisites
    if not st.session_state["api_key"]:
        st.warning("⚠️ Please enter your Groq API key in the sidebar first.")
        st.stop()

    if not st.session_state["aspice_doc_text"]:
        st.warning("⚠️ Please upload an ASPICE 4.0 document in the sidebar first.")
        st.stop()

    # Add user message
    st.session_state["messages"].append({
        "role": "user",
        "type": "text",
        "content": user_input,
    })

    # Add "thinking" system message
    st.session_state["messages"].append({
        "role": "system",
        "content": "🔄 Pipeline running — Writer → Verifier → Judge...",
    })

    st.rerun()


# ─── Pipeline execution (runs after rerun when last message is system) ────────

last_msg = st.session_state["messages"][-1] if st.session_state["messages"] else None

if last_msg and last_msg["role"] == "system" and "Pipeline running" in last_msg.get("content", ""):
    # Find the user topic (second to last message)
    user_topic = ""
    for m in reversed(st.session_state["messages"]):
        if m["role"] == "user":
            user_topic = m["content"]
            break

    logs = []

    def callback(stage: str, msg: str):
        logs.append((stage, msg))

    try:
        groq_client = GroqClient(
            api_key=st.session_state["api_key"],
            model=st.session_state["model"],
        )
        orchestrator = OrchestratorAgent(
            groq_client,
            max_iterations=st.session_state["max_iterations"],
        )

        with st.spinner(f"⚙️ Running pipeline for: {user_topic}..."):
            results = orchestrator.run(
                user_topic=user_topic,
                aspice_context=st.session_state["aspice_doc_text"],
                callback=callback,
            )

        # Remove the "thinking" system message
        st.session_state["messages"] = [
            m for m in st.session_state["messages"]
            if not (m["role"] == "system" and "Pipeline running" in m.get("content", ""))
        ]

        # Add result message
        avg = results.get("judge_scores", {}).get("average_score", 0)
        grade = results.get("judge_scores", {}).get("grade", "—")
        verdict = results.get("judge_scores", {}).get("verdict", "—")

        st.session_state["messages"].append({
            "role": "assistant",
            "type": "result",
            "topic": user_topic,
            "content": f"Documentation generated for: **{user_topic}**",
            "results": results,
            "logs": logs,
        })

        st.session_state["messages"].append({
            "role": "assistant",
            "type": "text",
            "content": (
                f"✅ Done! Here are your results above.<br>"
                f"Judge score: <strong>{avg:.1f}/10</strong> · Grade: <strong>{grade}</strong> · "
                f"Verdict: <strong>{verdict}</strong><br><br>"
                "You can ask me to document another process anytime!"
            ),
        })

    except Exception as e:
        st.session_state["messages"] = [
            m for m in st.session_state["messages"]
            if not (m["role"] == "system" and "Pipeline running" in m.get("content", ""))
        ]
        st.session_state["messages"].append({
            "role": "assistant",
            "type": "text",
            "content": f"❌ Pipeline failed: {str(e)}",
        })

    st.rerun()
