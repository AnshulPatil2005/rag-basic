from fastapi import APIRouter,Depends,HTTPException,status,UploadFile,File
from sqlalchemy.orm import Session
from typing import Annotated,List
from .. import models, schemas, oauth2
from ..database import get_db
from ..services.pdf_service import extract_text_from_pdf, split_into_chunks
from ..services.embed_service import get_embedding

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

@router.post("/upload")
async def upload_pdf(file:UploadFile,
                     db: Annotated[Session,Depends(get_db)],
                     current_user: Annotated[models.User,Depends(oauth2.get_current_user)]
                     ):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are allowed"
        )
    
    file_bytes = await file.read()

    new_document = models.Document(
        filename=file.filename,
        file_size=len(file_bytes),
        ower_id=current_user.id
                )
    db.add(new_document)
    db.commit()
    db.refresh(new_document)

    text= extract_text_from_pdf(file_bytes)
    chunks = split_into_chunks(text)
    for index, chunk_text in enumerate(chunks):
        embedding=get_embedding(chunk_text)

        chunk=models.Chunk(
            text=chunk_text,
            chunk_index=index,
            embedding=embedding,
            document_id=new_document.id
        )
        db.add(chunk)
        db.commit()

        return new_document
@router.get("/", response_model=List[schemas.DocumentResponse])
def get_documents(
    db: Annotated[Session,Depends(get_db)],
    current_user: Annotated[models.User,Depends(oauth2.get_current_user)]
):
    documents=db.query(models.Document).filter(
        models.Document.owner_id == current_user.id
    
    ).all()
    return documents
@router.delete("{document_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Annotated[Session,Depends(get_db)],
    current_user: Annotated[models.User,Depends(oauth2.get_current_user)]

):
    document =db.query(models.Document).filter(
        models.Document.id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    if document.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this document"
        )
    db.delete(document)
    db.commit()
    
    
    



