from sqlalchemy import create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from dotenv import load_dotenv
import os
load_dotenv()
DATABASE_URL=os.getenv("DATABASE_URL")

engine = create_async_engine(DATABASE_URL)
AsyncSessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)

Base=declarative_base()

async def get_session():
    async with AsyncSessionLocal() as session:
        yield session
    



