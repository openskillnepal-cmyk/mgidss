import hashlib
import io
import json
from datetime import date
from pathlib import Path
from typing import Any
from uuid import UUID

import pandas as pd
from fastapi import HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.storage import StorageBackend, get_storage_backend
from app.models import (
    AuditLog,
    DataSource,
    DatasetRecord,
    ImportedDataset,
    ResearchProject,
    User,
)

DATASET_EXTENSIONS = {"csv", "xlsx", "json"}
MAX_DATASET_BYTES = 25 * 1024 * 1024


def _serialize_cell(val: Any) -> Any:
    if pd.isna(val):
        return None
    if hasattr(val, "isoformat"):
        return val.isoformat()
    if isinstance(val, (int, float, bool, str)):
        return val
    return str(val)


def _load_dataframe(file_type: str, raw_bytes: bytes) -> pd.DataFrame:
    if file_type == "csv":
        return pd.read_csv(io.BytesIO(raw_bytes))
    if file_type == "xlsx":
        return pd.read_excel(io.BytesIO(raw_bytes))
    if file_type == "json":
        parsed = json.loads(raw_bytes.decode("utf-8"))
        if isinstance(parsed, dict):
            parsed = [parsed]
        if not isinstance(parsed, list):
            raise ValueError("JSON dataset must be an array of objects or a single object.")
        return pd.DataFrame(parsed)
    raise ValueError(f"Unsupported dataset type: {file_type}")


def get_dataset_or_404(db: Session, dataset_id: UUID) -> ImportedDataset:
    ds = db.scalar(select(ImportedDataset).where(ImportedDataset.id == dataset_id))
    if not ds:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found.")
    return ds


def list_datasets(
    db: Session,
    project_id: UUID | None = None,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[ImportedDataset]:
    stmt = select(ImportedDataset)
    if project_id is not None:
        stmt = stmt.where(ImportedDataset.project_id == project_id)
    if search:
        stmt = stmt.where(ImportedDataset.name.ilike(f"%{search.strip()}%"))
    stmt = stmt.order_by(ImportedDataset.created_at.desc()).limit(limit).offset(offset)
    return list(db.scalars(stmt).all())


async def upload_and_import_dataset(
    db: Session,
    file: UploadFile,
    user: User,
    name: str | None = None,
    description: str | None = None,
    project_id: UUID | None = None,
    source_id: UUID | None = None,
    required_columns: list[str] | None = None,
    geographic_coverage_text: str | None = None,
    temporal_coverage_start: date | None = None,
    temporal_coverage_end: date | None = None,
    storage: StorageBackend | None = None,
) -> ImportedDataset:
    filename = file.filename or "dataset"
    ext = Path(filename).suffix.lower().lstrip(".")
    if ext not in DATASET_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported dataset format '.{ext}'. Allowed: csv, xlsx, json.",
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
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Dataset file is empty.")
    if len(raw_bytes) > MAX_DATASET_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Dataset file exceeds 25 MB limit.",
        )

    backend = storage or get_storage_backend()
    storage_key, file_hash, size_bytes = backend.save_bytes("datasets", filename, raw_bytes)

    dataset = ImportedDataset(
        project_id=project_id,
        source_id=source_id,
        name=(name or Path(filename).stem).strip(),
        description=description,
        file_type=ext,
        storage_key=storage_key,
        file_hash=file_hash,
        file_size_bytes=size_bytes,
        geographic_coverage_text=geographic_coverage_text,
        temporal_coverage_start=temporal_coverage_start,
        temporal_coverage_end=temporal_coverage_end,
        status="Uploaded",
        created_by=user.id,
    )
    db.add(dataset)
    db.flush()

    try:
        df = _load_dataframe(ext, raw_bytes)
    except Exception as exc:
        dataset.status = "Failed"
        dataset.validation_errors_json = [{"row_index": -1, "error": f"Parse error: {exc}"}]
        db.add(
            AuditLog(
                user_id=user.id,
                action="dataset.import_failed",
                resource_type="imported_dataset",
                resource_id=str(dataset.id),
                details={"error": str(exc)},
            )
        )
        db.commit()
        db.refresh(dataset)
        return dataset

    columns_meta = [{"name": str(col), "dtype": str(df[col].dtype)} for col in df.columns]
    dataset.columns_json = columns_meta
    dataset.row_count = int(len(df))

    req_cols = [c.strip() for c in (required_columns or []) if c.strip()]
    missing_cols = [c for c in req_cols if c not in df.columns]
    if missing_cols:
        dataset.status = "Failed"
        dataset.rejected_row_count = dataset.row_count
        dataset.validation_errors_json = [
            {
                "row_index": -1,
                "error": f"Missing required column(s): {', '.join(missing_cols)}",
            }
        ]
        db.commit()
        db.refresh(dataset)
        return dataset

    seen_hashes: set[str] = set()
    valid_count = 0
    rejected_count = 0
    skipped_count = 0
    errors: list[dict] = []

    for idx, row in df.iterrows():
        raw_dict = {str(col): _serialize_cell(row[col]) for col in df.columns}
        canonical = json.dumps(raw_dict, sort_keys=True, ensure_ascii=False)
        row_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

        # Check all-empty row
        if all(v is None or (isinstance(v, str) and not v.strip()) for v in raw_dict.values()):
            rejected_count += 1
            err_msg = "Row is completely empty."
            errors.append({"row_index": int(idx), "error": err_msg, "raw_data": raw_dict})
            db.add(
                DatasetRecord(
                    dataset_id=dataset.id,
                    row_index=int(idx),
                    raw_data=raw_dict,
                    row_hash=row_hash,
                    is_valid=False,
                    validation_error=err_msg,
                )
            )
            continue

        # Check duplicate row within dataset
        if row_hash in seen_hashes:
            skipped_count += 1
            err_msg = "Duplicate row skipped."
            errors.append({"row_index": int(idx), "error": err_msg, "raw_data": raw_dict})
            continue
        seen_hashes.add(row_hash)

        # Validate required columns have non-empty values
        missing_vals = [
            c
            for c in req_cols
            if raw_dict.get(c) is None or (isinstance(raw_dict.get(c), str) and not raw_dict[c].strip())
        ]
        if missing_vals:
            rejected_count += 1
            err_msg = f"Missing required value(s) for: {', '.join(missing_vals)}"
            errors.append({"row_index": int(idx), "error": err_msg, "raw_data": raw_dict})
            db.add(
                DatasetRecord(
                    dataset_id=dataset.id,
                    row_index=int(idx),
                    raw_data=raw_dict,
                    row_hash=row_hash,
                    is_valid=False,
                    validation_error=err_msg,
                )
            )
            continue

        normalized = {
            k: (v.strip() if isinstance(v, str) else v) for k, v in raw_dict.items()
        }
        valid_count += 1
        db.add(
            DatasetRecord(
                dataset_id=dataset.id,
                row_index=int(idx),
                raw_data=raw_dict,
                normalized_data=normalized,
                row_hash=row_hash,
                is_valid=True,
            )
        )

    dataset.valid_row_count = valid_count
    dataset.rejected_row_count = rejected_count
    dataset.skipped_row_count = skipped_count
    dataset.validation_errors_json = errors[:100]

    if valid_count == 0 and dataset.row_count > 0:
        dataset.status = "Failed"
    elif rejected_count > 0 or skipped_count > 0:
        dataset.status = "Partial"
    else:
        dataset.status = "Imported"

    db.add(
        AuditLog(
            user_id=user.id,
            action="dataset.imported",
            resource_type="imported_dataset",
            resource_id=str(dataset.id),
            details={
                "name": dataset.name,
                "row_count": dataset.row_count,
                "valid_row_count": valid_count,
                "rejected_row_count": rejected_count,
                "skipped_row_count": skipped_count,
                "status": dataset.status,
            },
        )
    )
    db.commit()
    db.refresh(dataset)
    return dataset


def get_dataset_preview(
    db: Session, dataset_id: UUID, limit: int = 25
) -> tuple[ImportedDataset, list[DatasetRecord]]:
    dataset = get_dataset_or_404(db, dataset_id)
    records = list(
        db.scalars(
            select(DatasetRecord)
            .where(DatasetRecord.dataset_id == dataset_id)
            .order_by(DatasetRecord.row_index.asc())
            .limit(limit)
        ).all()
    )
    return dataset, records
