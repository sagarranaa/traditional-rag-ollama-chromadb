# Traditional RAG with Ollama and ChromaDB

A local, beginner-friendly Retrieval-Augmented Generation application. Upload PDF, TXT, or Markdown documents, store their embeddings in ChromaDB, retrieve relevant chunks, and ask the local Llama 3 model questions grounded in those documents.

## Stack

- **Python 3.12** — application language
- **Streamlit** — user interface
- **Ollama + Llama 3** — local answer generation
- **Ollama + nomic-embed-text** — local text embeddings
- **ChromaDB** — persistent vector database
- **pypdf** — PDF text extraction

No OpenAI API key or paid model API is required. The models run through your local Ollama service.

## Architecture

```text
                    DOCUMENT INGESTION
 PDF / TXT / MD
       |
       v
 Document Processor (pypdf / text decoder)
       |
       v
 Text Chunking (chunk size + overlap)
       |
       v
 Ollama Embedding Model (nomic-embed-text)
       |
       v
 ChromaDB (persistent vector collection)


                    QUESTION / ANSWER
 User Question
       |
       v
 Ollama Embedding Model (nomic-embed-text)
       |
       v
 ChromaDB Similarity Search (top-k chunks)
       |
       v
 Retrieved Context + User Question
       |
       v
 Ollama LLM (llama3)
       |
       v
 Answer with source references
```

## Project structure

```text
traditional-rag-ollama-chromadb/
├── app.py                  # Streamlit interface
├── config.py               # Environment-based configuration
├── document_processor.py   # PDF/text extraction and chunking
├── rag_pipeline.py         # Embedding, Chroma retrieval, LLM generation
├── requirements.txt
├── .env.example
├── .gitignore
├── sample_company_handbook.md
├── dummy_company_handbook.pdf  # Ready-to-upload, searchable sample PDF
├── create_dummy_pdf.py        # Regenerate the sample PDF
├── tests/
│   └── test_document_processor.py
└── chroma_db/              # Created automatically; ignored by Git
```

## Prerequisites

1. Python 3.10 or newer (tested with Python 3.12).
2. Ollama installed and running.
3. The following models available locally:

```bash
ollama pull llama3:latest
ollama pull nomic-embed-text:latest
ollama list
```

Your current Ollama installation already has both model names listed, so you should not need to download them again.

## Setup

Open a terminal:

```bash
cd /home/sagar/Desktop/traditional-rag-ollama-chromadb

# Create an isolated environment (recommended)
python -m venv .venv
source .venv/bin/activate

# Install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Create your local configuration
cp .env.example .env
```

If you prefer to use your existing Anaconda Python environment, activate that environment and run the pip install command without creating a virtual environment.

## Start the application

Make sure Ollama is running. If it is not already running:

```bash
ollama serve
```

In another terminal:

```bash
cd /home/sagar/Desktop/traditional-rag-ollama-chromadb
source .venv/bin/activate
streamlit run app.py
```

Open the local URL printed by Streamlit, usually http://localhost:8501.

If using your existing Anaconda environment, run `streamlit run app.py` from that environment instead.

## How to use

1. Open the Streamlit application.
2. For a quick test, upload the included `dummy_company_handbook.pdf` (a fictional two-page company handbook with refund, support, delivery, security, and HR policies).
3. Upload one or more PDF, TXT, or Markdown files.
3. Click **Index uploaded documents**.
4. Wait for extraction, chunking, and embedding to finish.
5. Ask a question in the chat input.
6. Review the answer and expand **Retrieved source chunks** to inspect the exact text used.
7. Upload more documents later; ChromaDB persists the indexed chunks between restarts.

A file is identified by its name, page, chunk number, and content. Re-indexing the same unchanged file skips existing chunks rather than inserting duplicates. If you intentionally replace a document with different content but keep the same name, clear the knowledge base before re-indexing to avoid retaining old chunks.

## Configuration

Edit the local `.env` file:

| Variable | Default | Purpose |
|---|---|---|
| OLLAMA_HOST | http://127.0.0.1:11434 | Local Ollama server |
| OLLAMA_LLM_MODEL | llama3:latest | Text generation model |
| OLLAMA_EMBED_MODEL | nomic-embed-text:latest | Embedding model |
| CHROMA_PERSIST_DIRECTORY | ./chroma_db | Persistent vector database directory |
| CHROMA_COLLECTION_NAME | knowledge_base | Chroma collection |
| TOP_K | 4 | Number of chunks retrieved |
| CHUNK_SIZE | 1000 | Chunk size in characters |
| CHUNK_OVERLAP | 150 | Overlap between chunks |

**Important:** Use an embedding model consistently. If you change the embedding model, clear the existing Chroma collection and re-index all documents because vector dimensions and embedding spaces may differ.

## How this RAG implementation works

### 1. Document loading
PDF pages are extracted with pypdf. TXT and Markdown files are decoded as UTF-8.

### 2. Chunking
Each page is split into smaller overlapping text pieces. Overlap helps preserve context that might otherwise be cut at a chunk boundary.

### 3. Embeddings
The embedding model converts each chunk into a numerical vector. The same embedding model converts the user's question into a query vector.

### 4. Vector storage
ChromaDB stores the chunk text, metadata, and vectors persistently. This project uses cosine distance for similarity search.

### 5. Retrieval
ChromaDB returns the top-k chunks closest to the question vector.

### 6. Augmentation and generation
The retrieved chunks are inserted into a prompt with the user's question. Llama 3 generates an answer and is instructed to use only the supplied context and cite source numbers.

## Regenerate the sample PDF

![Uploading Screenshot from 2026-12-17 16-48-37.png…]()



The PDF is already included in the project. To regenerate it after editing the content in `create_dummy_pdf.py`, install the requirements and run:

```bash
python create_dummy_pdf.py
```

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Current limitations

- Scanned PDFs that contain images instead of selectable text need OCR; OCR is not included.
- Retrieval is basic vector similarity search. Hybrid search, reranking, query rewriting, and Graph RAG are future learning phases.
- The chat history is held in Streamlit session state; it is not a long-term conversation database.
- This is a local learning application, not a production multi-user service.
- The model can still make mistakes. Verify important answers against the displayed source chunks.

## Learning roadmap

1. Understand ingestion, chunking, embeddings, vector search, and grounded generation in this project.
2. Add metadata filtering and hybrid retrieval.
3. Add reranking and retrieval evaluation.
4. Build a knowledge graph with Neo4j.
5. Extend retrieval into Graph RAG and compare it with traditional RAG.
