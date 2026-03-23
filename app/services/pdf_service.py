import fitz 
import re
from typing import List

def extract_text_from_pdf(file_bytes: bytes)->str:
    pdf = fitz.open(stream=file_bytes,filetype="pdf")
    full_text= ""
    for page in pdf:
        full_text +=page.get_text()

    pdf.close()
    return full_text
def split_into_sentences(text: str,)->List[str]:
    #split text into sentences using punctuation patterns

    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])',text)

    return[s.strip() for s in sentences if s.strip()]

def chunk_text(text: str,chunk_size:int= 500,overlap_sentence: int =1)->List[dict]:
    sentences=split_into_sentences(text)

    if not sentences:
        return []
    
    chunks=[]
    current_sentences =[]
    current_length=0
    char_cursor=0

    for sentence in sentences:
        current_sentences.append(sentence)
        current_length +=len(sentence)

        if current_length>=chunk_size:
            chunk_str=" ".join(current_sentences)
            chunks.append({
                "text": chunk_str,
                "chunk_index": len(chunks),
                "chunk_start":char_cursor,
                "chunk_end":char_cursor+len(chunk_str),
                "section":"unknown"
            })
            char_cursor += len(chunk_str)

            current_sentences=current_sentences[-overlap_sentence:]
            current_length = sum(len(s) for s in current_sentences)

        if current_sentences:
            chunk_str=" ".join(current_sentences)
            chunks.append({
                "text": chunk_str,
                "chunk_index": len(chunks),
                "char_start": char_cursor,
                "char_end": char_cursor +len(chunk_str),
                "section": "unknown"
            })
    
        return chunks



