"""Streamlit UI for the local Traditional RAG project."""
from __future__ import annotations

import streamlit as st

from config import CHUNK_OVERLAP, CHUNK_SIZE, TOP_K
from rag_pipeline import RAGEngine

st.set_page_config(
    page_title="Local Document Chat | Traditional RAG",
    page_icon="📚",
    layout="wide",
)

st.title("📚 Chat with your documents")
st.caption("Traditional RAG • Ollama embeddings • ChromaDB • Llama 3")


@st.cache_resource
def get_engine() -> RAGEngine:
    return RAGEngine()


try:
    engine = get_engine()
except Exception as exc:
    st.error(f"Could not initialize ChromaDB: {exc}")
    st.stop()

with st.sidebar:
    st.header("RAG configuration")
    st.code("LLM: llama3:latest\nEmbeddings: nomic-embed-text:latest\nVector DB: ChromaDB", language="text")
    top_k = st.slider("Retrieved chunks (top-k)", min_value=1, max_value=10, value=TOP_K)
    chunk_size = st.number_input("Chunk size (characters)", min_value=300, max_value=2500, value=CHUNK_SIZE, step=100)
    overlap = st.number_input("Chunk overlap (characters)", min_value=0, max_value=500, value=CHUNK_OVERLAP, step=25)

    st.divider()
    stats = engine.stats()
    st.metric("Indexed chunks", stats["chunks"])
    st.caption(f"Chroma collection: {stats['collection']}")

    if st.button("Clear knowledge base", type="secondary", use_container_width=True):
        st.session_state["confirm_reset"] = True
    if st.session_state.get("confirm_reset"):
        st.warning("This deletes the local ChromaDB collection for this project.")
        confirm_col, cancel_col = st.columns(2)
        if confirm_col.button("Confirm clear", type="primary"):
            engine.reset()
            st.session_state["messages"] = []
            st.session_state["confirm_reset"] = False
            st.rerun()
        if cancel_col.button("Cancel"):
            st.session_state["confirm_reset"] = False
            st.rerun()

health_ok, health_message = engine.check_models()
if health_ok:
    st.success(health_message)
else:
    st.error(health_message)
    st.info("This project expects Ollama to be running locally. Start it with ollama serve if it is not already running.")
    st.stop()

st.subheader("1. Upload and index documents")
st.write("Upload PDF, TXT or Markdown files. Their text is split into overlapping chunks, embedded locally, and stored persistently in ChromaDB.")

uploaded_files = st.file_uploader(
    "Choose documents",
    type=["pdf", "txt", "md"],
    accept_multiple_files=True,
)

if st.button("Index uploaded documents", type="primary", disabled=not uploaded_files):
    progress = st.progress(0)
    summary = []
    for index, uploaded in enumerate(uploaded_files):
        try:
            result = engine.ingest(
                uploaded.name,
                uploaded.getvalue(),
                chunk_size=int(chunk_size),
                overlap=int(overlap),
            )
            summary.append(
                f"**{uploaded.name}** — added {result['added']} chunks; "
                f"skipped {result['skipped']} existing chunks."
            )
        except Exception as exc:
            summary.append(f"**{uploaded.name}** — failed: {exc}")
        progress.progress((index + 1) / len(uploaded_files))
    for line in summary:
        st.markdown(f"- {line}")
    st.success(f"Indexing finished. Total stored chunks: {engine.stats()['chunks']}")

st.divider()
st.subheader("2. Ask questions")
st.write("Ask questions grounded in the documents you have indexed. Answers include source references when the context supports them.")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Retrieved source chunks"):
                for source in message["sources"]:
                    meta = source["metadata"]
                    st.markdown(
                        f"**[{source['citation']}] {meta.get('source', 'Unknown')} "
                        f"— page {meta.get('page', '?')} — chunk {meta.get('chunk', '?')}**"
                    )
                    st.write(source["text"])
                    st.caption(f"Cosine distance: {source['distance']:.4f}")

question = st.chat_input("Ask a question about your documents...")
if question:
    st.session_state["messages"].append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving relevant chunks and asking the local LLM..."):
            try:
                result = engine.answer(question, top_k=top_k)
                st.markdown(result["answer"])
                if result["sources"]:
                    with st.expander("Retrieved source chunks"):
                        for source in result["sources"]:
                            meta = source["metadata"]
                            st.markdown(
                                f"**[{source['citation']}] {meta.get('source', 'Unknown')} "
                                f"— page {meta.get('page', '?')} — chunk {meta.get('chunk', '?')}**"
                            )
                            st.write(source["text"])
                            st.caption(f"Cosine distance: {source['distance']:.4f}")
                st.session_state["messages"].append(
                    {"role": "assistant", "content": result["answer"], "sources": result["sources"]}
                )
            except Exception as exc:
                error_message = f"Something went wrong while answering: {exc}"
                st.error(error_message)
                st.session_state["messages"].append(
                    {"role": "assistant", "content": error_message, "sources": []}
                )

st.caption("Local learning project. Uploaded document content and embeddings are stored in this project's chroma_db directory.")
