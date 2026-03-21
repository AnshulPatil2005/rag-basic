
RAG-API - (Beginner lvl application of FASTAPI)

A production-ready REST API that lets users upload PDF documents 
and ask questions about them using AI.

Built with FastAPI, PostgreSQL, pgvector and Ollama (local AI).

 Features
- 🔐 JWT Authentication (register, login)
- 📄 PDF Upload & Processing
- 🧠 RAG Pipeline (Retrieval Augmented Generation)
- 🤖 Local AI using Ollama (no API key needed)
- 🔍 Semantic Search using pgvector
- 💬 Chat History

 Tech Stack
- **Backend**: FastAPI, Python
- **Database**: PostgreSQL + pgvector
- **ORM**: SQLAlchemy
- **AI**: Ollama (llama3.2 + nomic-embed-text)
- **Auth**: JWT tokens + bcrypt

## Project Structure
```
app/
├── main.py
├── database.py
├── models.py
├── schemas.py
├── oauth2.py
├── utils.py
├── routers/
│   ├── auth.py
│   ├── documents.py
│   └── chat.py
└── services/
    ├── pdf_service.py
    ├── embed_service.py
    └── rag_service.py
```

## Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/rag-api.git
cd rag-api
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Install Ollama
Download from https://ollama.com and run:
```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

### 4. Setup PostgreSQL with pgvector
```bash
docker run -d --name pgvector-db \
  -e POSTGRES_PASSWORD=yourpassword \
  -e POSTGRES_DB=ragdb \
  -p 5432:5432 \
  ankane/pgvector
```

### 5. Create .env file
```
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/ragdb
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
OLLAMA_URL=http://localhost:11434
OLLAMA_EMBED_MODEL=nomic-embed-text
OLLAMA_CHAT_MODEL=llama3.2
```

### 6. Run the app
```bash
uvicorn app.main:app --reload
```

### 7. Open API docs
```
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | /auth/register | Register new user | ❌ |
| POST | /auth/login | Login and get token | ❌ |
| POST | /documents/upload | Upload PDF | ✅ |
| GET | /documents/ | List your PDFs | ✅ |
| DELETE | /documents/{id} | Delete a PDF | ✅ |
| POST | /chat/ask | Ask a question | ✅ |
| GET | /chat/history | Get chat history | ✅ |
