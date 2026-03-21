from typing import List
import ollama
from dotenv import load_dotenv
import os
import logging
import re
load_dotenv()
logger = logging.getLogger(__name__)
EMBED_MODEL= os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
#nomic-embed-text supports up to 8192
#~4 chars per token on average , so 8192*4=~32768 chars

MAX_CHARS=30000

def clean_text(text: str) ->str:
    text = re.sub(r'\s+',' ',text)
    text=text.strip()
    return text
def get_embedding(text: str)->List[float]:
    text=clean_text(text)
    #empty 
    if not text:
        raise ValueError("Cannot embed empty text")
    
    #overflow
    if len(text)>MAX_CHARS:
        logger.warning(
            f"Text length{len(text)} exceeds limit {MAX_CHARS}."
            f"Trucating. This should not happen if chunking is correct."
        )
        text = text[:MAX_CHARS]
    try:
        response=ollama.embeddings(
            model=EMBED_MODEL,
            prompt=text
        )
        return response["embedding"]
    except Exception as e:

        raise RuntimeError(
            f"Embedding failed.Is Ollama running and is" 
            f"'{EMBED_MODEL}'pulled ? Original error: {e}"
        )from e
def get_embeddings_batch(texts: List[str])->List[List[float]]:

    embeddings = []

    for i,text in enumerate(texts):
        try:
                embedding = get_embedding(text)
                embeddings.append(embedding)
        except Exception as e:
                logger.error(f"Failed to embed chunk {i}: {e}")

                embeddings.append([0.0]*768)
            
    return embeddings