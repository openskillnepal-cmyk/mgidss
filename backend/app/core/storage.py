import hashlib
import os
import re
from abc import ABC, abstractmethod
from pathlib import Path
from uuid import uuid4

from app.core.config import get_settings


class StorageBackend(ABC):
    """Abstract file storage backend (local disk in MVP, S3/object storage in future)."""

    @abstractmethod
    def save_bytes(self, subdir: str, original_filename: str, data: bytes) -> tuple[str, str, int]:
        """Store bytes and return (storage_key, sha256_hex, size_bytes)."""

    @abstractmethod
    def read_bytes(self, storage_key: str) -> bytes:
        """Read stored bytes by storage_key."""

    @abstractmethod
    def exists(self, storage_key: str) -> bool:
        """Check whether storage_key exists."""

    @abstractmethod
    def delete(self, storage_key: str) -> None:
        """Delete stored object if it exists."""


class LocalStorageBackend(StorageBackend):
    """Local filesystem storage rooted at STORAGE_ROOT."""

    def __init__(self, root_dir: str | Path) -> None:
        self.root = Path(root_dir).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _safe_filename(filename: str) -> str:
        base = os.path.basename(filename or "upload.bin")
        cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base)
        return cleaned[:180] or "upload.bin"

    def _resolve_key(self, storage_key: str) -> Path:
        candidate = (self.root / storage_key).resolve()
        if not str(candidate).startswith(str(self.root)):
            raise ValueError("Invalid storage key path traversal attempt.")
        return candidate

    def save_bytes(self, subdir: str, original_filename: str, data: bytes) -> tuple[str, str, int]:
        safe_sub = re.sub(r"[^A-Za-z0-9_/-]", "", subdir).strip("/") or "uploads"
        safe_name = self._safe_filename(original_filename)
        storage_key = f"{safe_sub}/{uuid4().hex}_{safe_name}"
        target = self._resolve_key(storage_key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        sha256_hex = hashlib.sha256(data).hexdigest()
        return storage_key, sha256_hex, len(data)

    def read_bytes(self, storage_key: str) -> bytes:
        target = self._resolve_key(storage_key)
        return target.read_bytes()

    def exists(self, storage_key: str) -> bool:
        target = self._resolve_key(storage_key)
        return target.is_file()

    def delete(self, storage_key: str) -> None:
        target = self._resolve_key(storage_key)
        if target.is_file():
            target.unlink()


def get_storage_backend() -> StorageBackend:
    settings = get_settings()
    return LocalStorageBackend(settings.STORAGE_ROOT)
