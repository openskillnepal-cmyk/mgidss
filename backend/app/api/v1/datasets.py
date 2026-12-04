from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_session, get_current_user
from app.core.database import get_db
from app.models import User, UserSession
from app.schemas.data_management import DatasetPreviewResponse, ImportedDatasetResponse
from app.services import dataset_service

router = APIRouter(prefix="/datasets", tags=["datasets"])


@router.get("", response_model=list[ImportedDatasetResponse])
def list_datasets(
    project_id: UUID | None = Query(default=None),
    search: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ImportedDatasetResponse]:
    return dataset_service.list_datasets(
        db, project_id=project_id, search=search, limit=limit, offset=offset
    )


@router.post(
    "/upload",
    response_model=ImportedDatasetResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_dataset(
    file: UploadFile = File(...),
    name: str | None = Form(default=None),
    description: str | None = Form(default=None),
    project_id: UUID | None = Form(default=None),
    source_id: UUID | None = Form(default=None),
    required_columns: str | None = Form(default=None),
    geographic_coverage_text: str | None = Form(default=None),
    temporal_coverage_start: date | None = Form(default=None),
    temporal_coverage_end: date | None = Form(default=None),
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> ImportedDatasetResponse:
    req_cols = [c.strip() for c in required_columns.split(",")] if required_columns else None
    return await dataset_service.upload_and_import_dataset(
        db=db,
        file=file,
        user=current[0],
        name=name,
        description=description,
        project_id=project_id,
        source_id=source_id,
        required_columns=req_cols,
        geographic_coverage_text=geographic_coverage_text,
        temporal_coverage_start=temporal_coverage_start,
        temporal_coverage_end=temporal_coverage_end,
    )


@router.get("/{dataset_id}/preview", response_model=DatasetPreviewResponse)
def preview_dataset(
    dataset_id: UUID,
    limit: int = Query(default=25, ge=1, le=100),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DatasetPreviewResponse:
    dataset, records = dataset_service.get_dataset_preview(db, dataset_id, limit=limit)
    return DatasetPreviewResponse(dataset=dataset, preview_rows=records)
