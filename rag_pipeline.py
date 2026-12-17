"""Traditional RAG pipeline: Ollama embeddings -> Chroma -> Ollama LLM."""
from __future__ import annotations

import hashlib
from typing import Any

import chromadb
import ollama

from config import (
    CHROMA_DIR,
    COLLECTION_NAME,
    EMBED_MODEL,
    LLM_MODEL,
    OLLAMA_HOST,
    TOP_K,
)
from document_processor import TextChunk, build_chunks


def _field(response: Any, name: str):
    """Support both dict-like and typed Ollama client responses."""
    if isinstance(response, dict):
        return response[name]
    return getattr(response, name)


class RAGEngine:
    def __init__(self):
        self.ollama = ollama.Client(host=OLLAMA_HOST)
        self.chroma = chromadb.PersistentClient(path=CHROMA_DIR)
        self.collection = self.chroma.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def check_models(self) -> tuple[bool, str]:
        try:
            tags = self.ollama.list()
            available = {
                model.get("name") or model.get("model")
                for model in _field(tags, "models")
            }
            missing = [
                model for model in (LLM_MODEL, EMBED_MODEL)
                if model not in available
            ]
            if missing:
                return False, (
                    "Missing Ollama model(s): "
                    + ", ".join(missing)
                    + ". Pull them with: ollama pull <model-name>"
                )
            return True, "Ollama is connected and both configured models are available."
        except Exception as exc:
            return False, (
                f"Cannot connect to Ollama at {OLLAMA_HOST}. "
                f"Start Ollama and try again. Details: {exc}"
            )

    def _embed(self, texts: list[str]) -> list[list[float]]:
        response = self.ollama.embed(model=EMBED_MODEL, input=texts)
        return _field(response, "embeddings")

    @staticmethod
    def _chunk_id(chunk: TextChunk) -> str:
        raw = (
            f"{chunk.metadata['source']}|{chunk.metadata['page']}|"
            f"{chunk.metadata['chunk']}|{chunk.text}"
        )
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def ingest(self, file_name: str, file_bytes: bytes, chunk_size: int, overlap: int) -> dict:
        chunks = build_chunks(file_name, file_bytes, chunk_size, overlap)
        ids = [self._chunk_id(chunk) for chunk in chunks]

        existing = self.collection.get(ids=ids, include=[])
        existing_ids = set(existing.get("ids", []))
        new_items = [
            (chunk_id, chunk)
            for chunk_id, chunk in zip(ids, chunks)
            if chunk_id not in existing_ids
        ]

        if not new_items:
            return {"added": 0, "skipped": len(chunks), "total_chunks": len(chunks)}

        new_ids = [item[0] for item in new_items]
        new_chunks = [item[1] for item in new_items]
        embeddings = self._embed([chunk.text for chunk in new_chunks])

        self.collection.add(
            ids=new_ids,
            documents=[chunk.text for chunk in new_chunks],
            metadatas=[chunk.metadata for chunk in new_chunks],
            embeddings=embeddings,
        )
        return {
            "added": len(new_items),
            "skipped": len(chunks) - len(new_items),
            "total_chunks": len(chunks),
        }

    def retrieve(self, question: str, top_k: int = TOP_K) -> list[dict]:
        if self.collection.count() == 0:
            return []

        query_embedding = self._embed([question])[0]
        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"],
        )

        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]

        retrieved = []
        for index, (document, metadata, distance) in enumerate(
            zip(documents, metadatas, distances), start=1
        ):
            retrieved.append(
                {
                    "citation": index,
                    "text": document,
                    "metadata": metadata or {},
                    "distance": distance,
                }
            )
        return retrieved

    def answer(self, question: str, top_k: int = TOP_K) -> dict:
        retrieved = self.retrieve(question, top_k=top_k)
        if not retrieved:
            return {
                "answer": "I don't have any indexed documents yet. Upload and index a PDF, TXT or Markdown file first.",
                "sources": [],
            }

        context_parts = []
        for item in retrieved:
            meta = item["metadata"]
            source_label = f"[{item['citation']}] {meta.get('source', 'Unknown source')}, page {meta.get('page', '?')}"
            context_parts.append(f"{source_label}\n{item['text']}")

        context = "\n\n".join(context_parts)
        prompt = f"""You are a careful document question-answering assistant.
Answer the user's question using ONLY the context below.
If the context does not contain the answer, clearly say that you cannot find the answer in the uploaded documents.
Do not make up facts. Cite supporting sources using their square-bracket numbers, for example [1] or [2].

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:"""

        response = self.ollama.generate(
            model=LLM_MODEL,
            prompt=prompt,
            options={"temperature": 0.1, "num_ctx": 8192},
        )
        answer_text = _field(response, "response").strip()
        return {"answer": answer_text, "sources": retrieved}

    def stats(self) -> dict:
        return {"chunks": self.collection.count(), "collection": COLLECTION_NAME}

    def reset(self) -> None:
        self.chroma.delete_collection(COLLECTION_NAME)
        self.collection = self.chroma.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
