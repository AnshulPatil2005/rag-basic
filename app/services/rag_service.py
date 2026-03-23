import ollama
from sqlalchemy.orm import Session
from dotenv import load_dotenv
import os
import logging

from .. import models
from .embed_service import get_embedding ,clean_text

load_dotenv()

CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "llama3.2")
logger = logging.getLogger(__name__)
RETRIEVE_K=10
RERANK_K=3

#prompt template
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


def rerank(query: str,chunks:list,top_k:int = RERANK_K)->list:
    stopwords={
        "what", "is", "the", "a", "an", "of", "in", "on",
        "at", "to", "for", "how", "does", "do", "are", "was",
        "were", "will", "can", "i", "my", "your", "this", "that"
    }

    query_words= set(query.lower().split())-stopwords

    if not query_words:
        return chunks[:top_k]
    
    scored=[]
    for chunk in chunks:
        chunk_words = set(chunk.text.lower().split())
        overlap =len(query_words & chunk_words)
        scored.append((chunk,overlap))
    
    scored.sort(key=lambda x: x[1],reverse=True)
    return [chunk for chunk,_ in scored[:top_k]]


def search_similar_chunks(
    query: str,
    db: Session,
    document_id: int = None,
    limit: int = RETRIEVE_K
)->list:
    clean_query = clean_text(query)
    query_embedding = get_embedding(query)

    chunks_query = db.query(models.Chunk)

    if document_id:
        chunks_query = chunks_query.filter(
            models.Chunk.document_id == document_id
        )

    chunks = chunks_query.order_by(
        models.Chunk.embedding.cosine_distance(query_embedding)
    ).limit(limit).all()

    return chunks


def build_prompt(question: str, chunks: list) -> str:
    context_parts=[]
    for i,chunk in enumerate(chunks,1):
        context_parts.append(f"[{i}] {chunk.text}")
    context = "\n\n".join(context_parts)
    context="\n\n".join(context_parts)
    
    return PROMPT_TEMPLATE.format(
    context=context,
    question=question
    )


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

    candidates =search_similar_chunks(
        query=question,
        db=db,
        document_id=document_id,
        limit=RETRIEVE_K
    )

    if not candidates:
        return {
            "answer": "No relevant documents found. Please upload a PDF first.",
            "sources": [],
            "chunks":[]
        }
    top_chunks = rerank(question, candidates, top_k=RERANK_K)

    prompt = build_prompt(question, chunks)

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
            f"Generation failed.Is Ollama running and is"
            f"'{CHAT_MODEL}' pulled? Error:{e}"
        )from e

    sources = list(set([
        chunk.document.filename for chunk in top_chunks
        if hasattr(chunk,'document') and chunk.document
    ]))

    return {
        "answer": answer,
        "sources": sources,
         "chunks":  [chunk.text for chunk in top_chunks]

    }

    