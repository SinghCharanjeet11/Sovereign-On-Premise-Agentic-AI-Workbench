"""Where generated deliverables live: bytes in storage, a row in ``artifacts``.

Implements ``ArtifactsPort`` so Part 01 can serve downloads after its own
authorisation check.
"""

from __future__ import annotations

import io
import logging
from uuid import UUID

from sqlalchemy import func, select

from app.core.storage import storage
from app.db.database import SessionLocal
from app.db.models.artifact import ArtifactRecord
from app.schemas.shared import Artifact

logger = logging.getLogger("workbench.artifacts")


def _to_schema(record: ArtifactRecord) -> Artifact:
    return Artifact(
        artifact_id=record.id,
        task_id=record.task_id,
        type=record.type,
        storage_path=record.storage_path,
        validation_status=record.validation_status,
    )


class ArtifactStore:
    def save(
        self, *, task_id: UUID, artifact_type: str, filename: str, payload: bytes
    ) -> ArtifactRecord:
        storage_path, size_bytes, _ = storage.save(
            io.BytesIO(payload), owner_id=task_id, filename=filename
        )
        with SessionLocal() as db:
            attempt = (
                db.scalar(
                    select(func.count()).where(ArtifactRecord.task_id == task_id)
                )
                or 0
            ) + 1
            record = ArtifactRecord(
                task_id=task_id,
                type=artifact_type,
                filename=filename,
                storage_path=storage_path,
                size_bytes=size_bytes,
                attempt=attempt,
            )
            db.add(record)
            db.commit()
            db.refresh(record)
            return record

    def record(self, artifact_id: UUID) -> ArtifactRecord | None:
        with SessionLocal() as db:
            return db.get(ArtifactRecord, artifact_id)

    def read_bytes(self, artifact_id: UUID) -> bytes | None:
        record = self.record(artifact_id)
        if record is None or not storage.exists(record.storage_path):
            return None
        return storage.read(record.storage_path)

    def set_validation(self, artifact_id: UUID, status: str, detail: dict) -> None:
        with SessionLocal() as db:
            record = db.get(ArtifactRecord, artifact_id)
            if record is None:
                logger.warning("validation for unknown artifact %s", artifact_id)
                return
            record.validation_status = status
            record.validation_detail = detail
            db.commit()

    # --- ArtifactsPort ---

    def get(self, artifact_id: UUID) -> Artifact | None:
        record = self.record(artifact_id)
        return _to_schema(record) if record else None

    def list_for_task(self, task_id: UUID) -> list[Artifact]:
        with SessionLocal() as db:
            rows = db.scalars(
                select(ArtifactRecord)
                .where(ArtifactRecord.task_id == task_id)
                .order_by(ArtifactRecord.created_at)
            ).all()
            return [_to_schema(row) for row in rows]


artifact_store = ArtifactStore()
