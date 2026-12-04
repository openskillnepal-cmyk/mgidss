import io
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

import pandas as pd
from docx import Document as DocxDocument
from fastapi import HTTPException, UploadFile, status
from pypdf import PdfReader
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.storage import StorageBackend, get_storage_backend
from app.models import AuditLog, DataSource, ImportedDocument, ResearchProject, User

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt", "csv", "xlsx", "json"}
MAX_UPLOAD_BYTES = 25 * 1024 * 1024  # 25 MB


def _extract_content(file_type: str, data: bytes) -> tuple[str, dict]:
    """Extract text and structural metadata from supported document formats."""
    if file_type == "txt":
        text = data.decode("utf-8", errors="replace")
        return text, {"char_count": len(text), "line_count": len(text.splitlines())}

    if file_type == "json":
        parsed = json.loads(data.decode("utf-8"))
        pretty = json.dumps(parsed, indent=2, ensure_ascii=False)
        kind = type(parsed).__name__
        count = len(parsed) if isinstance(parsed, (list, dict)) else 1
        return pretty, {"json_root_type": kind, "top_level_count": count}

    if file_type == "pdf":
        reader = PdfReader(io.BytesIO(data))
        pages_text = [page.extract_text() or "" for page in reader.pages]
        combined = "\n\n".join(pages_text).strip()
        return combined, {"page_count": len(reader.pages), "char_count": len(combined)}

    if file_type == "docx":
        doc = DocxDocument(io.BytesIO(data))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        combined = "\n".join(paragraphs)
        return combined, {"paragraph_count": len(paragraphs), "char_count": len(combined)}

    if file_type == "csv":
        df = pd.read_csv(io.BytesIO(data))
        preview = df.head(20).to_csv(index=False)
        return preview, {
            "row_count": int(len(df)),
            "columns": [str(c) for c in df.columns],
        }

    if file_type == "xlsx":
        df = pd.read_excel(io.BytesIO(data))
        preview = df.head(20).to_csv(index=False)
        return preview, {
            "row_count": int(len(df)),
            "columns": [str(c) for c in df.columns],
        }

    raise ValueError(f"Unsupported file type: {file_type}")


def get_document_or_404(db: Session, document_id: UUID) -> ImportedDocument:
    doc = db.scalar(select(ImportedDocument).where(ImportedDocument.id == document_id))
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Imported document not found."
        )
    return doc


def list_documents(
    db: Session,
    project_id: UUID | None = None,
    status_filter: str | None = None,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[ImportedDocument]:
    stmt = select(ImportedDocument)
    if project_id is not None:
        stmt = stmt.where(ImportedDocument.project_id == project_id)
    if status_filter:
        stmt = stmt.where(ImportedDocument.status == status_filter)
    if search:
        stmt = stmt.where(ImportedDocument.filename.ilike(f"%{search.strip()}%"))
    stmt = stmt.order_by(ImportedDocument.created_at.desc()).limit(limit).offset(offset)
    return list(db.scalars(stmt).all())


async def upload_and_process_document(
    db: Session,
    file: UploadFile,
    user: User,
    project_id: UUID | None = None,
    source_id: UUID | None = None,
    storage: StorageBackend | None = None,
) -> ImportedDocument:
    filename = file.filename or "upload"
    ext = Path(filename).suffix.lower().lstrip(".")
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '.{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}.",
        )

    if project_id is not None:
        proj = db.scalar(select(ResearchProject).where(ResearchProject.id == project_id))
        if not proj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    if source_id is not None:
        src = db.scalar(select(DataSource).where(DataSource.id == source_id))
        if not src:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Data source not found."
            )

    raw_bytes = await file.read()
    if len(raw_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty."
        )
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.",
        )

    backend = storage or get_storage_backend()
    storage_key, file_hash, size_bytes = backend.save_bytes("documents", filename, raw_bytes)

    existing_dup = db.scalar(
        select(ImportedDocument)
        .where(ImportedDocument.file_hash == file_hash)
        .order_by(ImportedDocument.created_at.asc())
    )

    doc = ImportedDocument(
        project_id=project_id,
        source_id=source_id,
        filename=filename,
        file_type=ext,
        storage_key=storage_key,
        file_size_bytes=size_bytes,
        file_hash=file_hash,
        is_duplicate=existing_dup is not None,
        duplicate_of_id=existing_dup.id if existing_dup else None,
        status="Uploaded",
        uploaded_by=user.id,
    )
    db.add(doc)
    db.flush()

    _run_extraction(doc, raw_bytes)

    db.add(
        AuditLog(
            user_id=user.id,
            action="document.uploaded",
            resource_type="imported_document",
            resource_id=str(doc.id),
            details={
                "filename": doc.filename,
                "file_type": doc.file_type,
                "status": doc.status,
                "is_duplicate": doc.is_duplicate,
                "project_id": str(project_id) if project_id else None,
            },
        )
    )
    db.commit()
    db.refresh(doc)
    return doc


def _run_extraction(doc: ImportedDocument, raw_bytes: bytes) -> None:
    try:
        extracted_text, meta = _extract_content(doc.file_type, raw_bytes)
        doc.extracted_text = extracted_text
        doc.metadata_json = meta
        doc.error_message = None
        doc.status = "Processed"
        doc.processed_at = datetime.now(timezone.utc)
    except Exception as exc:
        doc.status = "Failed"
        doc.error_message = f"Extraction failed: {exc}"
        doc.processed_at = datetime.now(timezone.utc)


def retry_document_extraction(
    db: Session,
    document_id: UUID,
    user: User,
    storage: StorageBackend | None = None,
) -> ImportedDocument:
    doc = get_document_or_404(db, document_id)
    if not doc.storage_key:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document has no stored file to re-process.",
        )
    backend = storage or get_storage_backend()
    if not backend.exists(doc.storage_key):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Original file missing from storage backend.",
        )

    raw_bytes = backend.read_bytes(doc.storage_key)
    _run_extraction(doc, raw_bytes)

    db.add(
        AuditLog(
            user_id=user.id,
            action="document.extraction_retried",
            resource_type="imported_document",
            resource_id=str(doc.id),
            details={"status": doc.status},
        )
    )
    db.commit()
    db.refresh(doc)
    return doc


def read_document_file(
    db: Session,
    document_id: UUID,
    storage: StorageBackend | None = None,
) -> tuple[ImportedDocument, bytes]:
    doc = get_document_or_404(db, document_id)
    if not doc.storage_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="No file associated with document."
        )
    backend = storage or get_storage_backend()
    if not backend.exists(doc.storage_key):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="File not found in storage."
        )
    return doc, backend.read_bytes(doc.storage_key)
