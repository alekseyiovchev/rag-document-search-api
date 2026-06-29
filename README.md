# RAG Document Search API

A FastAPI-based Retrieval-Augmented Generation service for indexing TXT and PDF documents and answering questions using relevant document context.

The project demonstrates practical integration of LLMs, embeddings, vector search, document processing, structured API responses, Docker, PostgreSQL, Qdrant, and automated tests.

## Features

* Upload TXT and PDF documents
* Extract document text
* Split text into overlapping chunks
* Generate embeddings using an OpenAI-compatible API
* Store vectors and metadata in Qdrant
* Store document metadata and processing status in PostgreSQL
* Ask questions across all documents or within a specific document
* Return answers together with source chunks
* Filter irrelevant results using a similarity threshold
* Delete documents, uploaded files, and associated vectors
* Run the application through Docker Compose
* Unit and API tests with mocked RAG services

## Tech Stack

* Python
* FastAPI
* PostgreSQL
* SQLAlchemy
* Qdrant
* OpenAI-compatible API
* BGE-M3 embeddings
* Qwen LLM
* Pydantic
* Docker Compose
* pytest

## Architecture

Document indexing:

```text
Document upload
    |
    v
FastAPI
    |
    +--> Save metadata to PostgreSQL
    |
    +--> Save uploaded file
    |
    +--> Extract text from TXT or PDF
    |
    +--> Split text into chunks
    |
    +--> Generate embeddings
    |
    +--> Store vectors and payloads in Qdrant
```

Question processing:

```text
Question
    |
    v
Generate question embedding
    |
    v
Search relevant chunks in Qdrant
    |
    v
Apply similarity threshold
    |
    v
Build context
    |
    v
Send context and question to the LLM
    |
    v
Return answer and source chunks
```

## Project Structure

```text
ai-knowledge-base-api/
├── app/
│   ├── api/
│   │   ├── documents.py
│   │   └── questions.py
│   ├── core/
│   │   └── config.py
│   ├── db/
│   │   ├── models.py
│   │   └── session.py
│   ├── schemas/
│   │   ├── documents.py
│   │   └── questions.py
│   ├── services/
│   │   ├── chunking.py
│   │   ├── document_parser.py
│   │   ├── embeddings.py
│   │   ├── llm.py
│   │   ├── rag.py
│   │   └── vector_store.py
│   └── main.py
├── sample_data/
│   └── refund_policy.txt
├── tests/
│   ├── test_chunking.py
│   ├── test_document_parser.py
│   └── test_questions_api.py
├── uploads/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Requirements

LM Studio must be installed and running on the host machine.

Load an LLM and an embedding model, for example:

```text
LLM: qwen/qwen3-4b-2507
Embeddings: BAAI/bge-m3
```

Start the LM Studio local server on:

```text
http://localhost:1234
```

Available models can be checked through:

```text
http://localhost:1234/v1/models
```

## Run with Docker

Create the local environment file:

```bash
cp .env.example .env
```

Build and start the application:

```bash
docker compose up --build
```

API documentation:

```text
http://localhost:8000/docs
```

Qdrant dashboard:

```text
http://localhost:6333/dashboard
```

## API Endpoints

### Health Check

```http
GET /health
```

### Upload a Document

```http
POST /documents
```

Example:

```bash
curl -X POST "http://localhost:8000/documents" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample_data/refund_policy.txt;type=text/plain"
```

Example response:

```json
{
  "id": "4dbe9a1d-5e1f-4a9e-af5b-1fe41d237926",
  "original_filename": "refund_policy.txt",
  "content_type": "text/plain",
  "status": "ready",
  "chunks_count": 1,
  "error_message": null,
  "created_at": "2026-06-29T20:29:34.615900Z",
  "updated_at": "2026-06-29T20:29:34.626188Z"
}
```

### List Documents

```http
GET /documents
```

### Get a Document

```http
GET /documents/{document_id}
```

### Ask a Question

```http
POST /ask
```

Example request:

```json
{
  "question": "How many days does a customer have to request a refund?",
  "document_id": null
}
```

Example response:

```json
{
  "answer": "A customer can request a full refund within 14 days of purchase.",
  "sources": [
    {
      "document_id": "4dbe9a1d-5e1f-4a9e-af5b-1fe41d237926",
      "filename": "refund_policy.txt",
      "chunk_index": 0,
      "score": 0.91,
      "text": "Customers can request a full refund within 14 days of purchase."
    }
  ]
}
```

If `document_id` is `null`, retrieval is performed across all indexed documents.

If `document_id` is provided, retrieval is restricted to that document.

For irrelevant questions, the API returns:

```json
{
  "answer": "The provided documents do not contain enough relevant information.",
  "sources": []
}
```

### Delete a Document

```http
DELETE /documents/{document_id}
```

Deleting a document removes:

* PostgreSQL metadata
* The uploaded file
* Qdrant chunks and vectors

Successful deletion returns:

```text
204 No Content
```

## Tests

Run tests locally:

```bash
pytest -v
```

Run tests through Docker:

```bash
docker compose run --rm api pytest -v
```

The tests cover:

* Text chunking
* Chunk overlap validation
* TXT document parsing
* Unsupported file handling
* FastAPI request validation
* Successful question responses
* Empty-source fallback responses
* API behavior with mocked RAG services

Current result:

```text
8 passed
```

## Data Storage

PostgreSQL stores:

```text
document id
original filename
stored filename
content type
processing status
chunks count
error message
timestamps
```

Qdrant stores:

```text
embedding vector
document id
filename
chunk index
chunk text
```

The upload volume stores original TXT and PDF files.

## Notes

Document indexing is synchronous. This keeps the project focused on LLM integration, embeddings, RAG, and vector search.

Scanned PDFs without an embedded text layer are not supported because OCR is not included.

## License

This project is available for educational and portfolio purposes.
