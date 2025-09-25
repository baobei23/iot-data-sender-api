from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import JSON, DateTime, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


def _generate_uuid() -> str:
    return str(uuid.uuid4())


class Detection(Base):
    __tablename__ = "detections"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_generate_uuid)

    # Optional metadata we might know early
    device_id: Mapped[Optional[str]] = mapped_column(String(128), index=True, nullable=True)
    classroom_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    detection_type: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    # Flexible parts
    student_ids: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)
    payload: Mapped[Optional[Dict[str, Any] | List[Any]]] = mapped_column(JSON, nullable=True)

    detected_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), index=True, nullable=True)
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    idempotency_key: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    source_ip: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)

    __table_args__ = (
        UniqueConstraint("device_id", "idempotency_key", name="uq_device_id_idem"),
    )
