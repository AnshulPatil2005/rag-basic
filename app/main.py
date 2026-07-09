from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import engine
from .models import Base
from .routers import auth, documents, chat


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="RAG API",
    description="Upload PDFs and ask questions about them using AI",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router)


@app.get("/")
def root():
    return {"message": "Welcome to RAG API"}