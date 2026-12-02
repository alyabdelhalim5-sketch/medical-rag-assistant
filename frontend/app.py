"""Streamlit Chat UI for the Medical RAG Assistant."""

from __future__ import annotations

import os
from typing import Any

import streamlit as st
from dotenv import load_dotenv

from api_client import APIConfig, BackendAPIError, MedicalRAGClient

load_dotenv()

st.set_page_config(
    page_title="Medical RAG Assistant",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

.main-header {
    background: linear-gradient(135deg, #0f4c5c 0%, #1d6f72 100%);
    padding: 1.35rem 1.6rem;
    border-radius: 14px;
    color: #ffffff;
    margin-bottom: 1rem;
    box-shadow: 0 4px 16px rgba(15, 76, 92, 0.16);
}
.main-header h1 {
    margin: 0;
    font-size: 1.65rem;
    font-weight: 700;
    letter-spacing: -0.01em;
}
.main-header p {
    margin: 0.35rem 0 0 0;
    font-size: 0.95rem;
    opacity: 0.92;
}

.safety-banner {
    background-color: #fff8e6;
    border-left: 5px solid #d97706;
    color: #78350f;
    padding: 0.85rem 1rem;
    border-radius: 8px;
    font-size: 0.9rem;
    margin-bottom: 1rem;
}

.emergency-banner {
    background-color: #fef2f2;
    border: 1px solid #fecaca;
    border-left: 6px solid #dc2626;
    color: #7f1d1d;
    padding: 0.85rem 1rem;
    border-radius: 8px;
    font-size: 0.92rem;
    font-weight: 500;
    margin-bottom: 0.75rem;
}

.citation-card {
    background-color: #f8fafc;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-left: 4px solid #0f766e;
    border-radius: 8px;
    padding: 0.75rem 0.95rem;
    margin-bottom: 0.6rem;
    font-size: 0.88rem;
}
.citation-title {
    color: #0f172a;
    font-weight: 600;
    margin-bottom: 0.25rem;
}
.citation-meta {
    color: #475569;
    font-size: 0.8rem;
    margin-bottom: 0.35rem;
}
.citation-excerpt {
    color: #1e293b;
    font-style: italic;
    line-height: 1.45;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

SAMPLE_QUESTIONS = [
    "What is the DASH eating plan and how does it help blood pressure?",
    "What are common symptoms and causes of COPD?",
    "What are the 4 steps to manage diabetes for life?",
    "What is the A1C test and what does it measure?",
    "What are the first aid steps for a conscious choking adult?",
    "What is the role of mitochondria inside a human cell?",
]


def init_session_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None


def get_client() -> MedicalRAGClient:
    api_url = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000")
    return MedicalRAGClient(APIConfig(base_url=api_url))


def render_citations(sources: list[dict[str, Any]]) -> None:
    if not sources:
        st.caption("No matching document excerpts exceeded the retrieval relevance threshold.")
        return

    with st.expander(f"Supporting Medical Citations ({len(sources)} sources)", expanded=True):
        for idx, src in enumerate(sources, start=1):
            page_str = f"Page {src['page_number']}" if src.get("page_number") else "Page N/A"
            sim_pct = f"{src.get('similarity_score', 0) * 100:.1f}%"
            url = src.get("source_url", "")
            link_html = (
                f' &middot; <a href="{url}" target="_blank">Original Source</a>' if url else ""
            )
            st.markdown(
                f"""
                <div class="citation-card">
                    <div class="citation-title">[{idx}] {src.get('document_title', src.get('document_name'))}</div>
                    <div class="citation-meta">
                        File: <code>{src.get('document_name')}</code> &middot;
                        <strong>{page_str}</strong> &middot;
                        {src.get('source', '')} &middot;
                        Relevance: <strong>{sim_pct}</strong>{link_html}
                    </div>
                    <div class="citation-excerpt">"{src.get('excerpt', '')}"</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_sidebar(client: MedicalRAGClient) -> int:
    with st.sidebar:
        st.subheader("System Configuration")
        st.caption(f"Backend API: `{client.config.base_url}`")

        top_k = st.slider(
            "Top-K Retrieved Passages",
            min_value=1,
            max_value=10,
            value=5,
            help="Number of top semantic document chunks supplied to the local LLM.",
        )

        st.divider()
        st.subheader("Backend Health")
        try:
            health = client.get_health()
            if health.get("status") == "healthy":
                st.success(
                    f"Online · {health.get('indexed_chunks', 0)} chunks · "
                    f"LLM: `{health.get('ollama_model', '')}`"
                )
            else:
                st.warning(
                    f"Degraded · Vector Store: {health.get('vector_store_ready')} · "
                    f"Ollama: {health.get('ollama_reachable')}"
                )
        except BackendAPIError as exc:
            st.error(str(exc))

        st.divider()
        st.subheader("Sample Questions")
        for idx, q in enumerate(SAMPLE_QUESTIONS):
            if st.button(q, key=f"sample_q_{idx}", use_container_width=True):
                st.session_state.pending_question = q

        st.divider()
        if st.button("Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        st.divider()
        st.info(
            "**Medical Safety Policy**\n\n"
            "- Educational medical information only.\n"
            "- Does **not** diagnose conditions or prescribe dosages.\n"
            "- Answers are grounded strictly in curated NIH, CDC, FDA, and public-health PDFs.\n"
            "- For emergencies, call local emergency services (e.g., 911) immediately."
        )
    return top_k


def submit_question(client: MedicalRAGClient, question: str, top_k: int) -> None:
    history_payload = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[-6:]
    ]

    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching medical documents and generating grounded response..."):
            try:
                result = client.ask_question(
                    question=question,
                    top_k=top_k,
                    conversation_history=history_payload,
                )
                if result.get("emergency_notice"):
                    st.markdown(
                        f'<div class="emergency-banner">{result["emergency_notice"]}</div>',
                        unsafe_allow_html=True,
                    )
                st.markdown(result["answer"])
                render_citations(result.get("sources", []))
                st.caption(
                    f"Model: `{result.get('model')}` · "
                    f"Grounded: `{result.get('grounded')}` · "
                    f"Latency: `{result.get('latency_ms')} ms`"
                )
                st.caption(result.get("disclaimer", ""))

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": result["answer"],
                        "sources": result.get("sources", []),
                        "emergency_notice": result.get("emergency_notice"),
                        "disclaimer": result.get("disclaimer"),
                        "meta": (
                            f"Model: `{result.get('model')}` · "
                            f"Grounded: `{result.get('grounded')}` · "
                            f"Latency: `{result.get('latency_ms')} ms`"
                        ),
                    }
                )
            except BackendAPIError as exc:
                error_msg = f"Unable to complete request: {exc}"
                st.error(error_msg)
                st.session_state.messages.append(
                    {"role": "assistant", "content": error_msg, "is_error": True}
                )


def main() -> None:
    init_session_state()
    client = get_client()

    st.markdown(
        """
        <div class="main-header">
            <h1>Medical RAG Assistant</h1>
            <p>AI-Powered Educational Medical Document Assistant · Grounded Local Retrieval &amp; Citations</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="safety-banner">
            <strong>Medical Disclaimer:</strong> This assistant provides educational health information
            grounded solely in curated public-health documents (NIH, CDC, FDA, and official first-aid guides).
            It does <strong>not</strong> provide medical diagnoses, prescriptions, or personalized treatment advice.
            Always consult a qualified healthcare professional, and call local emergency services for urgent symptoms.
        </div>
        """,
        unsafe_allow_html=True,
    )

    top_k = render_sidebar(client)

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg.get("emergency_notice"):
                st.markdown(
                    f'<div class="emergency-banner">{msg["emergency_notice"]}</div>',
                    unsafe_allow_html=True,
                )
            if msg.get("is_error"):
                st.error(msg["content"])
            else:
                st.markdown(msg["content"])
                if msg["role"] == "assistant":
                    render_citations(msg.get("sources", []))
                    if msg.get("meta"):
                        st.caption(msg["meta"])
                    if msg.get("disclaimer"):
                        st.caption(msg["disclaimer"])

    queued = st.session_state.pending_question
    st.session_state.pending_question = None

    user_input = st.chat_input("Ask a question about the medical documents (e.g., DASH diet, COPD, A1C, first aid)...")
    question_to_run = queued or user_input
    if question_to_run:
        submit_question(client, question_to_run.strip(), top_k)


if __name__ == "__main__":
    main()
