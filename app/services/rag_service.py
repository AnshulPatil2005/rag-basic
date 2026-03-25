import ollama
from sqlalchemy.orm import Session
from dotenv import load_dotenv
import os
import numpy as np
import logging

from .. import models
from .embed_service import get_embedding, clean_text
from .bm_service import BM25Index

load_dotenv()

CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "llama3.2")
logger = logging.getLogger(__name__)
RETRIEVE_K = 10
RERANK_K = 3
ALPHA = 0.7

PROMPT_TEMPLATE = """You are a helpful and precise question-answering assistant.
Answer the question using ONLY the information provided in the context below.

CONTEXT:
{context}

QUESTION:
{question}

INSTRUCTIONS:
- Answer directly and concisely
- Use only facts present in the context above
- If the context does not contain enough information to answer,
  respond with exactly: "The provided documents do not contain
  enough information to answer this question."
- Do not add information from outside the context
- Do not make assumptions beyond what is stated

ANSWER:"""


def _normalise(scores: np.ndarray) -> np.ndarray:
    mn, mx = scores.min(), scores.max()
    if mx == mn:
        return np.zeros_like(scores, dtype=float)
    return (scores - mn) / (mx - mn)


def rerank(query: str, chunks: list, top_k: int = RERANK_K) -> list:
    stopwords = {
        "what", "is", "the", "a", "an", "of", "in", "on",
        "at", "to", "for", "how", "does", "do", "are", "was",
        "were", "will", "can", "i", "my", "your", "this", "that"
    }

    query_words = set(query.lower().split()) - stopwords

    if not query_words:
        return chunks[:top_k]

    scored = []
    for chunk in chunks:
        chunk_words = set(chunk.text.lower().split())
        overlap = len(query_words & chunk_words)
        scored.append((chunk, overlap))

    scored.sort(key=lambda x: x[1], reverse=True)
    return [chunk for chunk, _ in scored[:top_k]]


def search_similar_chunks(
    query: str,
    db: Session,
    document_id: int = None,
    limit: int = RETRIEVE_K
) -> list:
    clean_query = clean_text(query)
    query_embedding = get_embedding(clean_query)

    chunks_query = db.query(models.Chunk)

    if document_id:
        chunks_query = chunks_query.filter(
            models.Chunk.document_id == document_id
        )

    chunks = chunks_query.order_by(
        models.Chunk.embedding.cosine_distance(query_embedding)
    ).limit(limit).all()

    return chunks


def search_bm25(query: str, db: Session, document_id: int = None, top_k: int = RETRIEVE_K) -> list:
    chunks_query = db.query(models.Chunk)

    if document_id:
        chunks_query = chunks_query.filter(
            models.Chunk.document_id == document_id
        )

    all_chunks = chunks_query.all()

    if not all_chunks:
        return []

    chunk_texts = [c.text for c in all_chunks]
    bm25 = BM25Index(chunk_texts)
    results = bm25.search(query, top_k=top_k)

    return [all_chunks[r["index"]] for r in results]


def search_hybrid(
    query: str,
    db: Session,
    document_id: int = None,
    top_k: int = RETRIEVE_K,
    alpha: float = ALPHA
) -> list:
    chunks_query = db.query(models.Chunk)

    if document_id:
        chunks_query = chunks_query.filter(
            models.Chunk.document_id == document_id
        )

    all_chunks = chunks_query.all()

    if not all_chunks:
        return []

    n = len(all_chunks)
    chunk_texts = [c.text for c in all_chunks]

    clean_query = clean_text(query)
    query_embedding = get_embedding(clean_query)

    vector_scores = np.array([
        1 - float(
            db.execute(
                "SELECT (:qv)::vector <=> (:cv)::vector",
                {
                    "qv": str(query_embedding),
                    "cv": str(c.embedding)
                }
            ).scalar()
        )
        for c in all_chunks
    ])

    bm25 = BM25Index(chunk_texts)
    bm25_results = bm25.search(query, top_k=n)

    bm25_scores = np.zeros(n)
    for result in bm25_results:
        bm25_scores[result["index"]] = result["score"]

    vector_norm = _normalise(vector_scores)
    bm25_norm = _normalise(bm25_scores)

    combined = alpha * vector_norm + (1 - alpha) * bm25_norm

    top_indices = np.argsort(combined)[::-1][:top_k]
    return [all_chunks[i] for i in top_indices]


def build_prompt(question: str, chunks: list) -> str:
    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        context_parts.append(f"[{i}] {chunk.text}")
    context = "\n\n".join(context_parts)

    return PROMPT_TEMPLATE.format(
        context=context,
        question=question
    )


def get_answer(
    question: str,
    db: Session,
    document_id: int = None,
    method: str = "hybrid"
) -> dict:

    if method == "bm25":
        candidates = search_bm25(question, db, document_id)
    elif method == "hybrid":
        candidates = search_hybrid(question, db, document_id)
    else:
        candidates = search_similar_chunks(question, db, document_id)

    if not candidates:
        return {
            "answer": "No relevant documents found. Please upload a PDF first.",
            "sources": [],
            "chunks": []
        }

    top_chunks = rerank(question, candidates, top_k=RERANK_K)

    prompt = build_prompt(question, top_chunks)

    try:
        response = ollama.chat(
            model=CHAT_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        answer = response["message"]["content"]
    except Exception as e:
        raise RuntimeError(
            f"Generation failed. Is Ollama running and is '{CHAT_MODEL}' pulled? Error: {e}"
        ) from e

    sources = list(set([
        chunk.document.filename for chunk in top_chunks
        if hasattr(chunk, "document") and chunk.document
    ]))

    return {
        "answer": answer,
        "sources": sources,
        "chunks": [chunk.text for chunk in top_chunks]
    }