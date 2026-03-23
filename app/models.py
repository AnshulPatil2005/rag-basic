from sqlalchemy import Integer,String , ForeignKey,Column,DateTime,Text
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector

class Base(DeclarativeBase):
    pass


class Document(Base):
    __tablename__="documents"
    id=Column(Integer,primary_key=True,nullable=False)
    filename =Column(String,nullable=False)
    file_size=Column(Integer,nullable=False)
    created_at=Column(DateTime(timezone=True),server_default=func.now())

    owner_id=Column(Integer, ForeignKey("user.id",ondelete="CASCADE"), nullable=False)#linking two tables together

    owner = relationship("User",back_populates="documents")
    chunks = relationship("Chunk", back_populates="document")

class User(Base):
    __tablename__="user"
    id =Column(Integer,primary_key=True,nullable=False)
    email=Column(String,nullable=False,unique=True)
    password=Column(String,nullable=False)
    created_at=Column(DateTime(timezone=True),server_default=func.now())

class Chunk(Base):
    __tablename__="chunks"
    id=Column(Integer,primary_key=True,nullable=False)
    text=Column(Text,nullable=False)
    chunk_idx=Column(Integer,nullable=False)
    embedding =Column(Vector(768))
    chunk_index = Column(Integer)
    chunk_start = Column(Integer)
    chunk_end=Column(Integer)

    

    





