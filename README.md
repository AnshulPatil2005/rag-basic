# RAG-API — Retrieval Augmented Generation System

A research-oriented REST API for document question-answering, built as a foundation for exploring and benchmarking RAG retrieval strategies. Implements a full local-first pipeline with JWT authentication, semantic search, and conversation history — with no external API key required.

> **Research context:** This project serves as the implementation base for ongoing research into advanced RAG architectures, including Graph RAG and Hypergraph Memory (HGMEM), building on findings from WildGraphBench (Wang et al., 2026) and HGMEM (Zhou et al., 2026).

---

## What this system does

A user uploads a PDF. The system extracts the text, splits it into chunks, converts each chunk into a vector embedding using a local model, and stores it in a vector database. When the user asks a question, the system finds the most semantically similar chunks and passes them — alongside the question — to a local LLM to generate a grounded answer. All answers are tied to your uploaded documents, dramatically reducing hallucination compared to raw LLM usage.

```
PDF Upload → Text Extraction → Chunking → Embedding (nomic-embed-text)
     → pgvector Storage → Semantic Search → Prompt Construction
          → Llama 3.2 Generation → Answer + Chat History
```

---

## Why this architecture matters

Standard LLMs hallucinate because they rely entirely on knowledge baked into their weights during training. RAG solves this by retrieving relevant evidence at query time and grounding the model's response in actual documents. This project implements the foundational vanilla RAG pipeline described in Lewis et al. (2021), which serves as the primary baseline in all major RAG benchmarks.

Key design decisions:
- **Local-first:** Ollama runs Llama 3.2 and nomic-embed-text entirely on your machine — no OpenAI API key, no data leaving your system, no cost per query.
- **pgvector over a dedicated vector DB:** Keeps the stack minimal — one Postgres instance handles both relational data (users, documents, chat history) and vector similarity search.
- **JWT authentication:** Every document and conversation is user-scoped. Multi-user safe from day one.

---

## Tech stack

| Layer | Technology | Purpose |
|---|---|---|
| API | FastAPI + Python | REST endpoints, request validation |
| Database | PostgreSQL + pgvector | Relational storage + vector similarity search |
| ORM | SQLAlchemy | Database models and migrations |
| Embeddings | Ollama (nomic-embed-text) | Convert text chunks to vectors locally |
| Generation | Ollama (Llama 3.2) | Answer generation from retrieved context |
| Auth | JWT + bcrypt | Secure user authentication |
| PDF parsing | PyMuPDF | Text extraction from uploaded PDFs |

---

## Project structure

```
app/
├── main.py               — FastAPI app init, router registration
├── database.py           — SQLAlchemy engine + session management
├── models.py             — ORM models: User, Document, Chunk, Conversation
├── schemas.py            — Pydantic request/response schemas
├── oauth2.py             — JWT token creation and verification
├── utils.py              — Password hashing, shared utilities
├── routers/
│   ├── auth.py           — /auth/register, /auth/login
│   ├── documents.py      — /documents/upload, list, delete
│   └── chat.py           — /chat/ask, /chat/history
└── services/
    ├── pdf_service.py    — PyMuPDF text extraction + chunking
    ├── embed_service.py  — Ollama embedding calls
    └── rag_service.py    — Vector search + prompt construction + LLM call
```

---

## Setup

### Prerequisites
- Python 3.10+
- Docker
- [Ollama](https://ollama.com) installed locally

### 1. Clone the repository

```bash
git clone https://github.com/buttercup-07/rag-basic.git
cd rag-basic
```

### 2. Create virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Pull local AI models

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

### 4. Start PostgreSQL with pgvector

```bash
docker run -d --name pgvector-db \
  -e POSTGRES_PASSWORD=yourpassword \
  -e POSTGRES_DB=ragdb \
  -p 5432:5432 \
  ankane/pgvector
```

### 5. Configure environment

Create a `.env` file in the root directory:

```env
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/ragdb
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
OLLAMA_URL=http://localhost:11434
OLLAMA_EMBED_MODEL=nomic-embed-text
OLLAMA_CHAT_MODEL=llama3.2
```

### 6. Run

```bash
uvicorn app.main:app --reload
```

Interactive API docs: `http://127.0.0.1:8000/docs`

---

## API reference

| Method | Endpoint | Description | Auth required |
|--------|----------|-------------|---------------|
| POST | `/auth/register` | Register new user | No |
| POST | `/auth/login` | Login, receive JWT token | No |
| POST | `/documents/upload` | Upload and index a PDF | Yes |
| GET | `/documents/` | List your uploaded documents | Yes |
| DELETE | `/documents/{id}` | Delete a document and its chunks | Yes |
| POST | `/chat/ask` | Ask a question about your documents | Yes |
| GET | `/chat/history` | Retrieve past conversations | Yes |

### Example: full flow

```bash
# 1. Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com", "password": "yourpassword"}'

# 2. Login — copy the access_token from the response
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com", "password": "yourpassword"}'

# 3. Upload a PDF
curl -X POST http://localhost:8000/documents/upload \
  -H "Authorization: Bearer <your_token>" \
  -F "file=@your_document.pdf"

# 4. Ask a question
curl -X POST http://localhost:8000/chat/ask \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the return policy?"}'
```

---

## Known limitations and planned improvements

This is a vanilla RAG implementation — it establishes the baseline. The following limitations directly motivate the research extensions planned for this project:

**Retrieval quality**
- Fixed-size chunking splits sentences mid-thought, reducing chunk coherence. Planned: sentence-aware chunking with overlap.
- Pure vector search misses exact keyword matches. Planned: BM25 + dense hybrid retrieval, which WildGraphBench (Wang et al., 2026) shows consistently outperforms either alone.

**Evaluation**
- No automatic answer quality measurement. Planned: RAGAS integration for faithfulness and answer relevancy scoring on every query.

**Multi-hop reasoning**
- Cannot answer questions that require connecting information across multiple documents or document sections. Planned: Graph RAG module with entity extraction and graph traversal, followed by hypergraph-based memory (HGMEM) for high-order relational reasoning.

---

## Research roadmap

This project is the implementation foundation for a planned research paper on Agentic Hypergraph Memory RAG (A-HGMEM), which combines:
- Agentic retrieval autonomy from A-RAG (paper 2)
- Hypergraph memory evolution from HGMEM (Zhou et al., 2026)
- Evaluation methodology from WildGraphBench (Wang et al., 2026)

| Phase | Target | Status |
|---|---|---|
| Vanilla RAG baseline | This repo | Done |
| Hybrid retrieval (BM25 + dense) | May 2025 | Planned |
| Graph RAG module | June 2025 | Planned |
| Hypergraph memory | July 2025 | Planned |
| A-HGMEM research paper | 2025 | In progress |

---

## References

- Lewis, P. et al. (2021). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. *NeurIPS*.
- Wang, P. et al. (2026). WildGraphBench: Benchmarking GraphRAG with Wild-Source Corpora. *arXiv:2602.02053*.
- Zhou, C. et al. (2026). Improving Multi-Step RAG with Hypergraph-Based Memory for Long-Context Complex Relational Modeling. *arXiv:2512.23959*.
- Edge, D. et al. (2025). From Local to Global: A Graph RAG Approach to Query-Focused Summarization. *arXiv:2404.16130*.

---

## License

MIT
