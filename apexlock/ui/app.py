"""
ApexLock Streamlit Demo.
User-guided flow: Step 1 → Step 2 → Step 3 → Verify.
"""

from pathlib import Path
import os

# Load .env locally; on Streamlit Cloud use st.secrets
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent.parent / ".env")
except Exception:
    pass

import streamlit as st

# Streamlit Cloud: inject secrets as env vars
if hasattr(st, "secrets") and st.secrets:
    for key in ["OPENAI_API_KEY", "ANTHROPIC_API_KEY"]:
        if key in st.secrets:
            os.environ[key] = str(st.secrets[key])
import httpx
import sys
from pathlib import Path

# Add parent for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

st.set_page_config(
    page_title="ApexLock",
    page_icon="🔒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for better UX
st.markdown("""
<style>
    .step-box {
        padding: 1rem 1.5rem;
        border-radius: 0.5rem;
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-left: 4px solid #0d6efd;
        margin: 1rem 0;
    }
    .success-box {
        padding: 1rem 1.5rem;
        border-radius: 0.5rem;
        background: #d1e7dd;
        border-left: 4px solid #198754;
        margin: 1rem 0;
    }
    .stButton > button {
        width: 100%;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    use_local = st.checkbox(
        "Run locally (recommended)",
        value=True,
        help="Uses your OpenAI key from .env. Uncheck to use API.",
    )
    api_url = st.text_input(
        "API URL (if not local)",
        "http://localhost:8000",
        help="Only used when 'Run locally' is unchecked.",
    )
    st.markdown("---")
    st.markdown("### 📜 About")
    st.caption("Open source • MIT license • Use freely")
    st.markdown("---")
    st.markdown("### 📖 How it works")
    st.markdown("""
    1. **Enter a question** — What do you want to verify?
    2. **Add sources** — Paste text or upload a file
    3. **Click Verify** — ApexLock finds evidence and returns a verified claim with citations
    """)
    st.markdown("---")
    st.markdown("### 📬 Contact & Support")
    st.markdown("""
    Open source • MIT • Use freely  
    **stelios.sunflower@gmail.com**  
    Support via PayPal welcome.
    """)

# Main content
st.title("🔒 ApexLock")
st.caption("Verification layer for LLM outputs — Evidence by default")
st.markdown("---")

# Session state
if "result" not in st.session_state:
    st.session_state.result = None
if "receipt" not in st.session_state:
    st.session_state.receipt = None

# Quick start
if st.button("🚀 Quick start: Load sample question + sources", type="secondary"):
    st.session_state.prefill_question = "What are the main benefits of the premium plan?"
    st.session_state.prefill_sources = """Our premium plan includes 24/7 customer support, unlimited storage, and priority access to new features.

Refunds are available within 30 days of purchase for any subscription. Contact support@company.com to request a refund.

The premium plan costs $29/month when billed annually, or $39/month when billed monthly."""
    st.rerun()

# Step 1: Question
st.markdown("### Step 1: Enter your question")
st.markdown("What would you like to verify? Ask a clear, specific question.")

sample_q = "What are the main benefits of the premium plan?"
if st.button("📋 Try with sample question", key="sample_q"):
    st.session_state.prefill_question = sample_q
    st.rerun()

default_q = st.session_state.get("prefill_question", "")
question = st.text_area(
    "Your question",
    value=default_q,
    placeholder="e.g., What is the refund policy for damaged items?",
    height=80,
    label_visibility="collapsed",
    key="question_input",
)
if not question.strip():
    st.info("💡 **Tip:** Be specific. Instead of 'Tell me about refunds', try 'What is the refund window for electronics?'")

st.markdown("---")

# Step 2: Sources
st.markdown("### Step 2: Add your sources")
st.markdown("Paste the text you want ApexLock to verify against. You can also upload a .txt file.")
col_src, col_upload = st.columns([2, 1])
with col_src:
    default_sources = st.session_state.get("prefill_sources", "")
    sources_input = st.text_area(
        "Paste your sources here",
        value=default_sources,
        placeholder="Paste documents, articles, or policy text here.\n\nSeparate different passages with a blank line.",
        height=220,
        label_visibility="collapsed",
        key="sources_input",
    )
with col_upload:
    uploaded_file = st.file_uploader("Or upload .txt", type=["txt"], label_visibility="visible")
    sample_sources_text = """Our premium plan includes 24/7 customer support, unlimited storage, and priority access to new features.

Refunds are available within 30 days of purchase for any subscription. Contact support@company.com to request a refund.

The premium plan costs $29/month when billed annually, or $39/month when billed monthly."""
    if st.button("📋 Try with sample sources", key="sample_src"):
        st.session_state.prefill_sources = sample_sources_text
        st.rerun()

if uploaded_file:
    sources_input = uploaded_file.read().decode()

# Parse sources
sources = [s.strip() for s in sources_input.split("\n\n") if s.strip()] if sources_input else []
if not sources and sources_input:
    sources = [s.strip() for s in sources_input.split("\n") if s.strip()]

if not sources and not sources_input:
    st.info("💡 **Tip:** Add at least one source. ApexLock will search these to find evidence for your question.")

st.markdown("---")

# Step 3: Verify
st.markdown("### Step 3: Verify")
st.markdown("Click the button below to run ApexLock. It will generate claims, find evidence, and return a verified answer with citations.")

def run_verification():
    if not question.strip():
        st.error("❌ Please enter a question in Step 1.")
        return
    if not sources:
        st.error("❌ Please add sources in Step 2 (paste text or upload a file).")
        return

    with st.spinner("🔄 Running ApexLock pipeline... This may take 30–60 seconds."):
        if use_local:
            try:
                from apexlock.core.pipeline import run_pipeline
                from apexlock.adapters.llm import OpenAIAdapter, OllamaAdapter
                from apexlock.config import load_config, config_to_pipeline_config
                import os

                config = load_config()
                pipeline_config = config_to_pipeline_config(config)
                provider = os.getenv("APEXLOCK_LLM_PROVIDER", "openai")
                if provider == "ollama":
                    adapter = OllamaAdapter()
                else:
                    adapter = OpenAIAdapter()
                result = run_pipeline(question, sources, adapter, config=pipeline_config)
                st.session_state.result = result
                st.session_state.receipt = result["receipt"]
            except Exception as e:
                st.error(f"Error: {e}")
                st.exception(e)
        else:
            try:
                with httpx.Client(timeout=120.0) as client:
                    r = client.post(
                        f"{api_url.rstrip('/')}/verify",
                        json={"question": question, "sources": sources},
                    )
                    r.raise_for_status()
                    result = r.json()
                    st.session_state.result = result
                    st.session_state.receipt = result["receipt"]
            except Exception as e:
                st.error(f"API Error: {e}")

col_btn, col_space = st.columns([1, 3])
with col_btn:
    verify_clicked = st.button("🔒 Verify", type="primary", use_container_width=True)

if verify_clicked:
    run_verification()
    st.rerun()

# Results
if st.session_state.result:
    result = st.session_state.result
    receipt = result.get("receipt", {})

    st.markdown("---")
    st.markdown("## ✅ Results")

    if result.get("abstained"):
        st.warning("**Abstained** — ApexLock could not find enough evidence to support a confident answer. Try adding more relevant sources or rephrasing your question.")
    else:
        st.markdown('<div class="success-box">', unsafe_allow_html=True)
        st.markdown(f"### Verified claim\n\n{receipt.get('claim', 'N/A')}")
        col_c, col_m = st.columns(2)
        with col_c:
            st.metric("Confidence", f"{receipt.get('confidence', 0):.0%}")
        with col_m:
            st.metric("Margin", f"{receipt.get('margin', 0):.3f}")
        st.markdown('</div>', unsafe_allow_html=True)

    # Claims breakdown
    scored = result.get("scored_claims", [])
    if scored:
        with st.expander("📊 View all claims and scores"):
            import pandas as pd
            df = pd.DataFrame(scored)
            st.dataframe(df, use_container_width=True)

    # Citations
    citations = receipt.get("citations", [])
    if citations:
        with st.expander("📎 View citations (evidence)"):
            for i, c in enumerate(citations, 1):
                st.markdown(f"**Citation {i}**")
                st.text(c.get("passage", "")[:600] + ("..." if len(c.get("passage", "")) > 600 else ""))
                st.markdown("---")

    # Receipt
    with st.expander("🔐 View signed receipt"):
        st.json(receipt)

# Disclaimer & About
st.markdown("---")
with st.expander("📜 About ApexLock & Disclaimer", expanded=False):
    st.markdown("""
    **What is ApexLock?**  
    ApexLock is an open-source verification layer for LLM outputs. It turns AI-generated answers into verifiable statements with citations, confidence scores, and signed receipts. The project is available on GitHub under the MIT license.

    **Use as you wish.**  
    You are free to use, modify, and distribute ApexLock in any way that suits your needs. There are no restrictions on commercial use, integration, or customization.

    **Ways to use ApexLock (all free):**
    - **Self-hosted** — Run on your own infrastructure
    - **API** — Integrate via REST endpoints
    - **Streamlit UI** — Use the web demo for quick verification
    - **Embedded** — Import as a Python library in your projects
    - **Docker** — Deploy with containers
    - **Model-agnostic** — Works with OpenAI, Anthropic, Ollama, and others

    **Support & contributions.**  
    Contributions, feedback, and community support are welcome. If you find ApexLock useful and wish to support its development, you can do so via PayPal.

    **Contact:**  
    **stelios.sunflower@gmail.com** — for support, collaboration, or any inquiries.  
    PayPal: stelios.sunflower@gmail.com
    """)
