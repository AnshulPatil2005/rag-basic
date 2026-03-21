import ollama
from sqlalchemy.orm import Session
from dotenv import load_dotenv
import os

from .. import models
from .embed_service import get_embedding

load_dotenv()

CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "llama3.2")


def search_similar_chunks(
    query: str,
    db: Session,
    document_id: int = None,
    limit: int = 3
):
    query_embedding = get_embedding(query)

    chunks_query = db.query(models.Chunk)

    if document_id:
        chunks_query = chunks_query.filter(
            models.Chunk.document_id == document_id
        )

    chunks = chunks_query.order_by(
        models.Chunk.embedding.l2_distance(query_embedding)
    ).limit(limit).all()

    return chunks


def build_prompt(question: str, chunks: list) -> str:
    context = "\n\n".join([chunk.text for chunk in chunks])

    prompt = f"""You are a helpful assistant.
Context:
{context}

Question: {question}

Answer:"""

    return prompt


def get_answer(
    question: str,
    db: Session,
    document_id: int = None
) -> dict:
    chunks = search_similar_chunks(
        query=question,
        db=db,
        document_id=document_id
    )

    if not chunks:
        return {
            "answer": "No relevant documents found. Please upload a PDF first.",
            "sources": []
        }

    prompt = build_prompt(question, chunks)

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

    sources = list(set([
        chunk.document.filename for chunk in chunks
    ]))

    return {
        "answer": answer,
        "sources": sources
    }