from typing import List
import ollama
from dotenv import load_dotenv
import os

load_dotenv()

EMBED_MODEL= os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")

def get_embedding(text: str)->List[float]:
    response=ollama.embeddings(
        model=EMBED_MODEL,
        prompt=text
    )
    return response["embedding"]