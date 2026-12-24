"""Local write-once object archive analogue for non-production verification.

Objects are written with exclusive create (``O_CREAT|O_EXCL``), flushed and
fsynced, then marked read-only. Existing keys are never overwritten: retrying
identical bytes is idempotent, while different bytes raise
``ObjectConflictError``. This is not a substitute for cloud ComplianceMode
WORM and must not be described as such.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path, PurePosixPath
from typing import Protocol

from icpdf.api.audit_store.models import ObjectConflictError, ObjectRef


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class AuditObjectStore(Protocol):
    """Minimal immutable object-store interface used by the ACC."""

    def put_if_absent(self, key: str, data: bytes) -> ObjectRef:
        """Create key with data, or return the matching existing ref."""

    def get(self, key: str) -> bytes:
        """Read object bytes or raise FileNotFoundError."""

    def exists(self, key: str) -> bool:
        """Return whether key exists."""


class LocalImmutableObjectStore:
    """Filesystem object store with write-once semantics."""

    def __init__(self, root: str | os.PathLike[str]) -> None:
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _path_for(self, key: str) -> Path:
        if not isinstance(key, str) or not key:
            raise ValueError("object key must be a non-empty string")
        pure = PurePosixPath(key)
        if pure.is_absolute() or ".." in pure.parts:
            raise ValueError("object key must be relative and must not contain '..'")
        path = (self.root / Path(*pure.parts)).resolve()
        try:
            path.relative_to(self.root)
        except ValueError:
            raise ValueError("object key escapes object store root") from None
        return path

    def put_if_absent(self, key: str, data: bytes) -> ObjectRef:
        if not isinstance(data, bytes):
            raise TypeError("object data must be bytes")
        path = self._path_for(key)
        digest = sha256_bytes(data)
        path.parent.mkdir(parents=True, exist_ok=True)
        created = False
        fd: int | None = None
        try:
            fd = os.open(
                str(path),
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0),
                0o444,
            )
            created = True
            view = memoryview(data)
            while view:
                written = os.write(fd, view)
                if written <= 0:
                    raise OSError("short write while creating immutable audit object")
                view = view[written:]
            os.fsync(fd)
            os.close(fd)
            fd = None
            try:
                os.chmod(path, 0o444)
            except OSError:
                # Read-only mode is defense in depth; exclusive create is the
                # primary write-once mechanism.
                pass
            self._fsync_directory(path.parent)
        except FileExistsError:
            if fd is not None:
                os.close(fd)
            existing = path.read_bytes()
            if sha256_bytes(existing) != digest:
                raise ObjectConflictError(
                    f"immutable audit object already exists with different bytes: {key}"
                ) from None
            return ObjectRef(key=key, sha256=digest, size=len(existing))
        except Exception:
            if fd is not None:
                os.close(fd)
            if created:
                try:
                    os.chmod(path, 0o600)
                    path.unlink()
                except OSError:
                    pass
            raise

        return ObjectRef(key=key, sha256=digest, size=len(data))

    def get(self, key: str) -> bytes:
        return self._path_for(key).read_bytes()

    def exists(self, key: str) -> bool:
        return self._path_for(key).is_file()

    @staticmethod
    def _fsync_directory(directory: Path) -> None:
        try:
            fd = os.open(str(directory), os.O_RDONLY)
        except OSError:
            return
        try:
            os.fsync(fd)
        except OSError:
            pass
        finally:
            os.close(fd)