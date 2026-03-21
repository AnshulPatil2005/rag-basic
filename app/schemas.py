from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional,List

class UserCreate(BaseModel):#registeration
    email:EmailStr
    password: str

class UserResponse(BaseModel):
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):

    id:Optional[int]=None


class DocumentResponse(BaseModel):#back after uploading
    id: int
    filename:str
    file_size: int
    created_at: datetime
    owner_id: int


class Config:
    from_attributes = True


class ChatRequest(BaseModel):
    question: str
    document_id: Optional[int] = None


class ChatResponse(BaseModel):
    #send back after answering 
    question:str
    answer:str
    sources: List[str]=[]

#later add chat history 


