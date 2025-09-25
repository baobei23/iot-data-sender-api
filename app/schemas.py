from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class DetectionIn(BaseModel):
    device_id: Optional[str] = Field(None, description="Unique id of IoT device")
    classroom_id: Optional[str] = Field(None, description="Classroom identifier")
    detection_type: Optional[str] = Field(None, description="face, presence, attendance, etc")

    student_ids: Optional[List[str]] = None
    payload: Optional[Dict[str, Any] | List[Any]] = Field(
        default=None, description="Flexible payload from device"
    )

    detected_at: Optional[datetime] = None

    # Idempotency
    idempotency_key: Optional[str] = Field(
        default=None,
        description="A stable key from the device to prevent duplicate ingestion",
        max_length=80,
    )


class DetectionOut(BaseModel):
    id: str
    device_id: Optional[str]
    classroom_id: Optional[str]
    detection_type: Optional[str]
    student_ids: Optional[List[str]]
    payload: Optional[Dict[str, Any] | List[Any]]
    detected_at: Optional[datetime]
    ingested_at: datetime

    class Config:
        from_attributes = True
