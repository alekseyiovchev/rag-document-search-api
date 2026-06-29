import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import Document
from app.db.session import get_db
from app.schemas.documents import DocumentResponse
from app.services.chunking import split_text
from app.services.document_parser import extract_text
from app.services.embeddings import EmbeddingService
from app.services.vector_store import VectorStore


router = APIRouter(prefix="/documents", tags=["documents"])
settings = get_settings()

ALLOWED_EXTENSIONS = {".txt", ".pdf"}


@router.post("", response_model=DocumentResponse, status_code=201)
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> Document:
    if not file.filename:
        raise HTTPException(400, "Filename is required")

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, "Only TXT and PDF files are supported")

    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid.uuid4()}{extension}"
    file_path = upload_dir / stored_filename

    document = Document(
        original_filename=file.filename,
        stored_filename=stored_filename,
        content_type=file.content_type,
        status="processing",
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    try:
        with file_path.open("wb") as output:
            shutil.copyfileobj(file.file, output)

        text = extract_text(file_path).strip()

        if not text:
            raise ValueError("Document contains no readable text")

        chunks = split_text(
            text=text,
            chunk_size=settings.chunk_size,
            overlap=settings.chunk_overlap,
        )

        embedding_service = EmbeddingService()
        embeddings = embedding_service.embed_many(chunks)

        vector_store = VectorStore()
        vector_store.save_chunks(
            document_id=document.id,
            filename=document.original_filename,
            chunks=chunks,
            embeddings=embeddings,
        )

        document.status = "ready"
        document.chunks_count = len(chunks)
        document.error_message = None

        db.commit()
        db.refresh(document)

        return document

    except Exception as exc:
        document.status = "failed"
        document.error_message = str(exc)

        db.commit()
        db.refresh(document)

        raise HTTPException(
            status_code=500,
            detail=f"Document indexing failed: {exc}",
        ) from exc

    finally:
        file.file.close()


@router.get("", response_model=list[DocumentResponse])
def list_documents(
    db: Session = Depends(get_db),
) -> list[Document]:
    return list(
        db.scalars(
            select(Document).order_by(Document.created_at.desc())
        )
    )


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> Document:
    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(404, "Document not found")

    return document


@router.delete("/{document_id}", status_code=204)
def delete_document(
    document_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> None:
    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(404, "Document not found")

    VectorStore().delete_document(document.id)

    file_path = Path(settings.upload_dir) / document.stored_filename
    file_path.unlink(missing_ok=True)

    db.delete(document)
    db.commit()