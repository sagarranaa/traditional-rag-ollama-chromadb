"""Load PDF/TXT/Markdown files and split them into searchable chunks."""
from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Iterable

from pypdf import PdfReader


@dataclass
class TextChunk:
    text: str
    metadata: dict


def extract_pages(file_name: str, file_bytes: bytes) -> list[dict]:
    """Return page-level text records so citations can point to PDF pages."""
    suffix = Path(file_name).suffix.lower()

    if suffix == ".pdf":
        reader = PdfReader(BytesIO(file_bytes))
        pages = []
        for page_number, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append({"text": text, "page": page_number})
        if not pages:
            raise ValueError(
                f"No readable text was found in {file_name}. "
                "It may be a scanned PDF; OCR is not included in this version."
            )
        return pages

    if suffix in {".txt", ".md"}:
        text = file_bytes.decode("utf-8", errors="replace").strip()
        if not text:
            raise ValueError(f"{file_name} is empty.")
        return [{"text": text, "page": 1}]

    raise ValueError("Supported file types are PDF, TXT and Markdown.")


def split_text(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[str]:
    """Simple, readable character chunker with overlap between neighboring chunks."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size.")

    text = " ".join(text.split())
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        # Prefer a word boundary near the end of the chunk.
        if end < len(text):
            boundary = text.rfind(" ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break
        start = max(end - overlap, start + 1)

    return chunks


def build_chunks(
    file_name: str,
    file_bytes: bytes,
    chunk_size: int = 1000,
    overlap: int = 150,
) -> list[TextChunk]:
    records = extract_pages(file_name, file_bytes)
    output: list[TextChunk] = []

    for page_record in records:
        pieces = split_text(page_record["text"], chunk_size, overlap)
        for chunk_number, piece in enumerate(pieces, start=1):
            output.append(
                TextChunk(
                    text=piece,
                    metadata={
                        "source": Path(file_name).name,
                        "page": page_record["page"],
                        "chunk": chunk_number,
                        "file_type": Path(file_name).suffix.lower().lstrip("."),
                    },
                )
            )

    return output
