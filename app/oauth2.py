from jose import jwt ,JWTError

from typing import Annotated
from datetime import datetime,timedelta,timezone
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from dotenv import load_dotenv
import os

from app import models
from app.schemas import TokenData
from app.database import get_db

load_dotenv()

SECRET_KEY=os.getenv("SECRET_KEY")
ALGORITHM=os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))
oauth2_scheme=OAuth2PasswordBearer(tokenUrl="auth/login")

def create_access_token(data: dict,expires_delta: timedelta |None=None):
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc)+expires_delta
        
    else:
        expire = datetime.now(timezone.utc)+timedelta(minutes=15)

    to_encode.update({"exp": expire})
    encode_jwt = jwt.encode(to_encode, SECRET_KEY,algorithm=ALGORITHM)
    return encode_jwt

async def get_current_user(
        token: Annotated[str,Depends(oauth2_scheme)],
        db: Session=Depends(get_db)

):
    credentials_exception=HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticated":"Bearer"},
    )

    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])

        user_id: str = payload.get("sub")

        if user_id is None:
            raise credentials_exception
        
        token_data=TokenData(id=int(user_id))

    except JWTError:
        raise credentials_exception

    user = db.query(models.User).filter(
        models.User.id == token_data.id
    ).first()

    if user is None:
        raise credentials_exception

    return user
