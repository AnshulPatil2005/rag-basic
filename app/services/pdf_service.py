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

def chunk_text(text: str,chunk_size:int= 500,overlap_sentence: int =1)->List[str]:
    sentences=split_into_sentences(text)

    if not sentences:
        return []
    
    chunks=[]
    current_sentences =[]
    current_length=0

    for sentence in sentences:
        current_sentences.append(sentence)
        current_sentences=len(sentence)

        if current_length>=chunk_size:
            chunk_text_str=" ".join(current_sentences)
            chunks.append(chunk_text_str)

            current_sentences=current_sentences[-overlap_sentence:]
            current_length = sum(len(s) for s in current_sentences)

        if current_sentences:
            chunks.append(" ".join(current_sentences))
    
        return chunks



