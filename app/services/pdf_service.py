import fitz 
from typing import List

def extract_text_from_pdf(file_bytes: bytes)->str:
    pdf = fitz.open(stream=file_bytes,filetype="pdf")
    full_text= ""
    for page in pdf:
        full_text +=page.get_text()

        pdf.close()
        return full_text
def split_into_chunks(text: str,chunk_size: int=500,overlap:int= 50)->List[str]:
    words = text.split()#list 
    chunks = []
    start = 0
    while start < len(words):
        end = start+chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start +=chunk_size - overlap#so that the words dont get cut 
