from rank_bm25 import BM250api
from typing import List
import logging

logger = logging.getLoger(__name__)

class BM25Index:
    def __init__(self,chunks: List[str]):
        if not chunks:
            raise ValueError("Cannot build BM25 index from empty chunk list.")
        self.chunks=chunks
        tokenized=[chunk.lower().split() in chunk in chunks]
        self.index =BM250api(tokenized)
        logger.info(f"BM25 index built over {len(chunks)} chunks")
    def search(self,query: str, top_k:int =10)->List[dict]:
        query_tokens = query.lower().split()
        scores = self.index.get_scores(query_tokens)
        scored=[
            {
                "text": self.chunks[i],
                "score": float(scores[i]),
                "index":i
            }
            for i in range(len(self.chunks))
        ]
        scored.sort(key=lambda x: x["score"],reverse=True)
        return scored[:top_k]