from typing import Annotated, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas, oauth2
from ..database import get_db
from ..services.rag_service import get_answer

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("/ask", response_model=schemas.ChatResponse)
def ask_question(
    request: schemas.ChatRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[models.User, Depends(oauth2.get_current_user)]
):
    result = get_answer(
        question=request.question,
        db=db,
        document_id=request.document_id
    )

    conversation = models.Conversation(
        question=request.question,
        answer=result["answer"],
        sources="|".join(result.get("sources", [])),
        user_id=current_user.id,
        document_id=request.document_id
    )
    db.add(conversation)
    db.commit()

    return schemas.ChatResponse(
        question=request.question,
        answer=result["answer"],
        sources=result.get("sources", [])
    )


@router.get("/history", response_model=List[schemas.ChatResponse])
def get_history(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[models.User, Depends(oauth2.get_current_user)]
):
    conversations = db.query(models.Conversation).filter(
        models.Conversation.user_id == current_user.id
    ).order_by(models.Conversation.created_at.desc()).limit(50).all()

    return [
        schemas.ChatResponse(
            question=c.question,
            answer=c.answer,
            sources=c.sources.split("|") if c.sources else []
        )
        for c in conversations
    ]