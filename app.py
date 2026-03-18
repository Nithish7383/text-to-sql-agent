import logging
import streamlit as st
from dotenv import load_dotenv
from src.database import create_sample_database, get_schema_info
from src.agent import run_pipeline

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Text-to-SQL Agent",
    page_icon="🗄️",
    layout="centered",
)

# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
.block-container { padding-top: 2rem; padding-bottom: 2rem; }
.stChatMessage { border-radius: 12px; }
.sql-box {
    background-color: #0d1117;
    border-left: 3px solid #238636;
    padding: 0.6rem 1rem;
    border-radius: 6px;
    margin-top: 0.5rem;
    font-size: 0.85rem;
    font-family: monospace;
    color: #7ee787;
    white-space: pre-wrap;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Starter questions
# ---------------------------------------------------------------------------
STARTER_QUESTIONS = [
    "📊 Show top 5 customers by total spending",
    "🏆 What is the best selling product?",
    "🌆 Which city has the most customers?",
    "📦 List all products with stock below 50",
    "💰 What is the total revenue?",
    "📅 How many orders were placed each month?",
]

# ---------------------------------------------------------------------------
# Init DB
# ---------------------------------------------------------------------------
create_sample_database()

# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("🗄️ Text-to-SQL Agent")
    st.write("Ask questions in plain English — AI writes SQL and returns answers.")
    st.markdown("---")

    st.subheader("⚙️ Tech Stack")
    st.write("• Groq LLM  (llama-3.1-8b-instant)")
    st.write("• SQLite Database")
    st.write("• Direct Pipeline  (no agent loop)")
    st.write("• Streamlit UI")
    st.markdown("---")

    st.subheader("🗂️ Database Schema")
    with st.expander("View tables & columns"):
        st.code(get_schema_info(), language="sql")
    st.markdown("---")

    st.subheader("🧠 Session")
    st.write(f"Messages: **{len(st.session_state.messages)}**")

    if st.button("🗑 Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    if st.session_state.messages:
        st.markdown("---")
        chat_export = "\n\n".join(
            f"{'You' if m['role'] == 'user' else 'Assistant'}: {m['content']}"
            for m in st.session_state.messages
        )
        st.download_button(
            label="📄 Download chat",
            data=chat_export,
            file_name="sql_session.md",
            mime="text/markdown",
            use_container_width=True,
        )

    st.markdown("---")
    st.caption("Built by Nithish · powered by Groq + SQLite")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("🗄️ Text-to-SQL Agent")
st.caption("Ask anything about the data in plain English · AI writes SQL · You get answers")
st.markdown("---")

# ---------------------------------------------------------------------------
# Render chat history
# ---------------------------------------------------------------------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------------------------------------------------------------------------
# Empty state — starter questions
# ---------------------------------------------------------------------------
if not st.session_state.messages:
    st.markdown("#### 💡 Try asking...")
    cols = st.columns(2)
    for i, question in enumerate(STARTER_QUESTIONS):
        with cols[i % 2]:
            if st.button(question, key=f"starter_{i}", use_container_width=True):
                import re
                clean_q = re.sub(r'^[\U00010000-\U0010ffff\u2600-\u26FF\u2700-\u27BF\U0001F300-\U0001F9FF]\s*', '', question).strip()
                st.session_state.pending_prompt = clean_q
                st.rerun()

# ---------------------------------------------------------------------------
# Chat input
# ---------------------------------------------------------------------------
prompt = st.chat_input("Ask a question about the data...") or st.session_state.pending_prompt

if st.session_state.pending_prompt:
    st.session_state.pending_prompt = None

if prompt:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Run pipeline
    with st.chat_message("assistant"):
        with st.spinner("Generating SQL and fetching results..."):
            result = run_pipeline(prompt)

        if result.get("error"):
            response = f"⚠️ {result['error']}"
            st.markdown(response)

        else:
            # Show plain English answer
            answer = result["answer"]
            st.markdown(answer)

            # Show SQL used
            with st.expander("🔍 View SQL Query"):
                st.code(result["sql"], language="sql")

            # Show raw results table
            if result["results"]:
                with st.expander("📊 View Raw Results"):
                    st.dataframe(result["results"], use_container_width=True)

            response = f"{answer}\n\n**SQL:** `{result['sql']}`"

    st.session_state.messages.append({"role": "assistant", "content": response})