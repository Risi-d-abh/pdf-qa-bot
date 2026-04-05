# PDF Document Q&A Bot Backend

A FastAPI backend for uploading PDF documents, creating an in-memory FAISS vector index per session, asking questions against document content with OpenAI, and storing chat history in PostgreSQL.

## Tech Stack

- Python 3.10+
- FastAPI
- Uvicorn
- SQLAlchemy
- PostgreSQL
- PyMuPDF (`fitz`)
- LangChain
- FAISS
- OpenAI API
- python-dotenv

## Project Structure

```text
.
├── db/
│   ├── __init__.py
│   ├── database.py
│   └── models.py
├── routes/
├── services/
├── .env.example
├── main.py
├── README.md
└── requirements.txt
```

## Setup

1. Create and activate a virtual environment.

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### macOS / Linux

```bash
python -m venv venv
source venv/bin/activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Create your environment file.

```bash
copy .env.example .env
```

If you are on macOS or Linux:

```bash
cp .env.example .env
```

4. Update `.env` with your credentials.

```env
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=postgresql://username:password@localhost:5432/pdf_qa_bot
```

## Database Note

This project uses PostgreSQL through SQLAlchemy. Make sure:

- PostgreSQL is installed and running
- The database in `DATABASE_URL` already exists
- The configured user has permission to connect and create tables

The application is expected to create tables on startup using SQLAlchemy metadata.

## Run the Application

Start the API with:

```bash
uvicorn main:app --reload
```

The API will typically be available at:

```text
http://127.0.0.1:8000
```

## API Endpoints

### 1. Upload PDF

**Endpoint:** `POST /upload`

Uploads a PDF file and associates its extracted chunks with a session ID.

**Request type:** `multipart/form-data`

**Form fields:**
- `file`: PDF file
- `session_id`: required session identifier

**Example curl:**

```bash
curl -X POST "http://127.0.0.1:8000/upload" -F "file=@sample.pdf" -F "session_id=session123"
```

**Expected response shape:**

```json
{
  "message": "PDF uploaded successfully",
  "session_id": "session123",
  "chunk_count": 12
}
```

### 2. Ask a Question

**Endpoint:** `POST /ask`

Asks a question using the uploaded PDF context for a given session.

**Request type:** `application/json`

**JSON body:**
- `question`: user question
- `session_id`: required session identifier

**Example curl:**

```bash
curl -X POST "http://127.0.0.1:8000/ask" -H "Content-Type: application/json" -d "{"question":"What is the document about?","session_id":"session123"}"
```

**Expected response shape:**

```json
{
  "session_id": "session123",
  "question": "What is the document about?",
  "answer": "Answer generated from document context.",
  "sources": [
    "Relevant chunk 1",
    "Relevant chunk 2",
    "Relevant chunk 3"
  ]
}
```

### 3. Get Chat History

**Endpoint:** `GET /history/{session_id}`

Returns the stored question and answer history for a session in ascending timestamp order.

**Example curl:**

```bash
curl "http://127.0.0.1:8000/history/session123"
```

**Expected response shape:**

```json
[
  {
    "id": 1,
    "session_id": "session123",
    "question": "What is the document about?",
    "answer": "Answer generated from document context.",
    "timestamp": "2024-01-01T12:00:00Z"
  }
]
```

## Notes

- FAISS indexes are stored in memory and are keyed by `session_id`
- If the server restarts, in-memory vector indexes are lost
- Chat history remains in PostgreSQL
- `/ask` depends on a previously uploaded document for the same `session_id`

## Development Summary

- `db/database.py` exposes `engine`, `SessionLocal`, `Base`, and `get_db()`
- `db/models.py` defines the `ChatHistory` SQLAlchemy model
- The app should import routes from `routes.upload`, `routes.ask`, and `routes.history`