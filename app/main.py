from fastapi import FastAPI
from .database import engine,Base
from .routers import auth,documents,chat

Base.metadata.create_all(bind=engine)

app=FastAPI(
    title="RAG API",
    description="Upload PDFs and ask questions about them using AI",
    version="1.0.0"
)

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router)

@app.get("/")
def root():
    return {"message":"Welcome to RAG API"}