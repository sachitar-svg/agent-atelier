
from __future__ import annotations

import streamlit as st

from src.config import settings
from src.crew_workflow import run_crew
from src.errors import EmptyTopicError, ModelConnectionError


st.set_page_config(
    page_title="Agent Atelier",
    page_icon="✦",
    layout="wide",
)


st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600;700&family=Playfair+Display:wght@700&display=swap');

.stApp {
    background: radial-gradient(
        circle at 85% 5%,
        #20304c 0,
        #101827 28%,
        #080d17 70%
    );
    color: #eef3ff;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
}

p, div, button, input, textarea {
    font-family: 'DM Sans', sans-serif;
}

.hero {
    padding: 2.2rem;
    border: 1px solid #33415f;
    border-radius: 24px;
    background: linear-gradient(
        135deg,
        rgba(25,39,65,.9),
        rgba(10,16,29,.82)
    );
    box-shadow: 0 18px 60px #0007;
    margin-bottom: 1.3rem;
}

.hero h1 {
    font-size: 3.1rem;
    margin: 0;
    background: linear-gradient(90deg,#fff,#7dd3fc,#c4b5fd);
    -webkit-background-clip: text;
    color: transparent;
}

.eyebrow {
    letter-spacing: .2em;
    text-transform: uppercase;
    color: #7dd3fc;
    font-weight: 700;
    font-size: .75rem;
}

.agent {
    padding: 1rem 1.2rem;
    border-radius: 16px;
    border: 1px solid #33415f;
    background: #111b2dbd;
    min-height: 120px;
}

.flow {
    color: #94a3b8;
    font-size: .9rem;
}

.metric {
    color: #7dd3fc;
    font-weight: 700;
}

.stButton > button {
    border: 0;
    border-radius: 12px;
    background: linear-gradient(90deg,#2563eb,#7c3aed);
    color: white;
    font-weight: 700;
    padding: .7rem 1.4rem;
}

/* Force visible text in Streamlit text areas */
html body .stApp div[data-testid="stTextArea"] textarea,
html body .stApp div[data-baseweb="textarea"] textarea {
    color: #111111 !important;
    -webkit-text-fill-color: #111111 !important;
    background: #ffffff !important;
    caret-color: #111111 !important;
    opacity: 1 !important;
    font-size: 16px !important;
    color-scheme: light !important;
    font-family: 'DM Sans', sans-serif !important;
}

html body .stApp div[data-testid="stTextArea"] textarea:focus,
html body .stApp div[data-baseweb="textarea"] textarea:focus {
    color: #111111 !important;
    -webkit-text-fill-color: #111111 !important;
    background: #ffffff !important;
    border: 2px solid #2563eb !important;
}

html body .stApp div[data-testid="stTextArea"] textarea::placeholder {
    color: #666666 !important;
    -webkit-text-fill-color: #666666 !important;
    opacity: 1 !important;
}

html body .stApp div[data-testid="stTextArea"] textarea::selection {
    background-color: #bfdbfe !important;
    color: #111111 !important;
}

/* ---- readability fixes: dark sidebar, header, labels, button ---- */
header[data-testid="stHeader"] { background: transparent !important; }

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#0f1a2e,#0a1120) !important;
    border-right: 1px solid #33415f;
}
section[data-testid="stSidebar"] * { color: #dbe6ff; }
section[data-testid="stSidebar"] h2 { color: #fff; }

label, [data-testid="stWidgetLabel"] p {
    color: #c7d6f5 !important;
    font-weight: 600 !important;
    font-size: .95rem !important;
}

.stButton > button, .stButton > button p {
    color: #ffffff !important;
    font-size: 1.05rem;
}
.stButton > button:hover { filter: brightness(1.12); }

.chip {
    display:inline-block; padding:.25rem .7rem; margin:.15rem .25rem .15rem 0;
    border:1px solid #33415f; border-radius:999px;
    background:#111b2dbd; color:#7dd3fc !important; font-size:.8rem; font-weight:600;
}

[data-testid="stMetric"] {
    background:#111b2dbd; border:1px solid #33415f;
    border-radius:16px; padding:.8rem 1rem;
}
[data-testid="stExpander"] {
    border:1px solid #33415f !important; border-radius:14px !important;
    background:#0d1626;
}
</style>

<div class="hero">
    <div class="eyebrow">Multi-agent systems lab</div>
    <h1>Agent Atelier ✦</h1>
    <p>Research deeply. Write clearly. Review relentlessly. All on your machine with CrewAI + Ollama.</p>
</div>
""",
    unsafe_allow_html=True,
)


# Sidebar
with st.sidebar:
    st.header("Run studio")
    st.markdown(
        f'<span class="chip">CrewAI</span><span class="chip">sequential</span>'
        f'<span class="chip">{settings.model}</span>',
        unsafe_allow_html=True,
    )
    st.caption(f"Ollama · {settings.base_url}")
    st.caption(f"Web sources per run · {settings.search_results}")
    if st.session_state.get("result"):
        if st.button("Clear result"):
            st.session_state.pop("result", None)
            st.rerun()


# Three agent cards
cols = st.columns(3)
for col, icon, title, copy in zip(
    cols,
    ["◉", "✎", "◇"],
    ["Researcher", "Writer", "Reviewer"],
    [
        "Builds an evidence brief and flags uncertainty.",
        "Turns the brief into a structured report.",
        "Checks clarity, coverage and unsupported claims.",
    ],
):
    col.markdown(
        f'<div class="agent"><h3>{icon} {title}</h3><p>{copy}</p></div>',
        unsafe_allow_html=True,
    )

st.markdown(
    '<p class="flow">Researcher → Writer → Reviewer (sees brief + draft)</p>',
    unsafe_allow_html=True,
)

topic = st.text_area(
    "Research topic",
    height=140,
    placeholder="e.g. How can small colleges adopt responsible AI?",
)

if st.button("Launch agent team", type="primary", use_container_width=True):
    try:
        with st.status("Agents are collaborating...", expanded=True) as status:
            st.write("Researcher → Writer → Reviewer running sequentially (this can take a few minutes on a local model)")
            result = run_crew(topic)
            status.update(label="Workflow complete", state="complete")
        st.session_state.result = result
        st.session_state.topic = topic.strip()

    except EmptyTopicError as exc:
        st.warning(str(exc))
    except ModelConnectionError as exc:
        st.error(f"Model connection problem: {exc}")
    except Exception as exc:
        st.error(f"Run failed: {exc}")
        st.info(f"Check that Ollama is running and `{settings.model}` is installed.")

result = st.session_state.get("result")
if result:
    st.subheader("Final reviewed report")
    if result.truncated:
        st.warning(
            "This report looks cut off. Use a larger model (e.g. llama3.2:3b), start Ollama "
            "with OLLAMA_CONTEXT_LENGTH=8192, or raise OLLAMA_MAX_TOKENS in .env."
        )
    st.markdown(result.final)

    st.download_button(
        "Download Markdown",
        data=result.final,
        file_name="agent-report.md",
        mime="text/markdown",
    )

    with st.expander("Researcher's evidence brief"):
        st.markdown(result.brief or "_Not available._")
    with st.expander("Writer's draft (before review)"):
        st.markdown(result.draft or "_Not available._")
