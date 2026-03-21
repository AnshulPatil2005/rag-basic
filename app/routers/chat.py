from datetime import timedelta
from typing import Annotated
from fastapi import APIRouter,Depends,HTTPException,status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from .. import models, schemas, oauth2
from ..database import get_db
from ..services.rag_service import get_answer
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/register",response_model=schemas.UserResponse)
def register(
    user:schemas.UserCreate,
    db: Annotated[Session,Depends(get_db)]

):
    existing_user = db.query(models.User).filter(
        models.User.email==user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered"
        )
    
    hashed_password = utils.hash_password(user.password)


    new_user = models.User(
        email=user.email,
        password=hashed_password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@router.post("/login",response_model=schemas.Token)
def login(
    form_data:Annotated[OAuth2PasswordRequestForm,Depends()],
    db: Annotated[Session,Depends(get_db)]
):
    user=db.query(models.User).filter(
        models.User.email == form_data.username
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            details="Incorrect email or password",
            headers={"WWW-Authenticate":"Bearer"}
        )
    
    if not utils.verify_password(form_data.password,user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            details="Incorrect email or password",
            headers={"WWW-Authenticate":"Bearer"}
        )
    
    access_token_expires= timedelta(
        minutes=oauth2.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    access_token=oauth2.create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )
    return schemas.Token(
        access_token=access_token,
        token_type="bearer"
    )

    

