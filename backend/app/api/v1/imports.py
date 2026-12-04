from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_session, get_current_user
from app.core.database import get_db
from app.models import User, UserSession
from app.schemas.data_management import ImportedDocumentResponse
from app.services import import_service

router = APIRouter(prefix="/imports", tags=["imports"])


@router.get("", response_model=list[ImportedDocumentResponse])
def list_imports(
    project_id: UUID | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    search: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ImportedDocumentResponse]:
    return import_service.list_documents(
        db,
        project_id=project_id,
        status_filter=status_filter,
        search=search,
        limit=limit,
        offset=offset,
    )


@router.post(
    "/upload",
    response_model=ImportedDocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: UploadFile = File(...),
    project_id: UUID | None = Form(default=None),
    source_id: UUID | None = Form(default=None),
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> ImportedDocumentResponse:
    return await import_service.upload_and_process_document(
        db=db,
        file=file,
        user=current[0],
        project_id=project_id,
        source_id=source_id,
    )


@router.get("/{import_id}", response_model=ImportedDocumentResponse)
def get_import(
    import_id: UUID,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ImportedDocumentResponse:
    return import_service.get_document_or_404(db, import_id)


@router.post("/{import_id}/retry", response_model=ImportedDocumentResponse)
def retry_import_extraction(
    import_id: UUID,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> ImportedDocumentResponse:
    return import_service.retry_document_extraction(db, import_id, current[0])


@router.get("/{import_id}/download")
def download_import_file(
    import_id: UUID,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    doc, content = import_service.read_document_file(db, import_id)
    return Response(
        content=content,
        media_type="application/octet-stream",
        headers={"Content-Disposition": f'attachment; filename="{doc.filename}"'},
    )
