from __future__ import annotations

from typing import Any, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response, status
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_db_session
from ..models import Detection
from ..schemas import DetectionIn, DetectionOut
from ..security import require_api_key

router = APIRouter(prefix="/detections", tags=["detections"])


@router.post("", response_model=DetectionOut, status_code=status.HTTP_201_CREATED)
async def create_detection(
    payload: DetectionIn,
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_db_session),
    _auth: Optional[str] = Depends(require_api_key),
    x_idempotency_key: Optional[str] = Header(default=None, convert_underscores=False),
) -> Any:
    idem_key = payload.idempotency_key or x_idempotency_key

    # If idempotency key present with device_id, check existing
    if idem_key and payload.device_id:
        existing_q = select(Detection).where(
            and_(Detection.device_id == payload.device_id, Detection.idempotency_key == idem_key)
        )
        result = await session.execute(existing_q)
        existing = result.scalars().first()
        if existing:
            response.status_code = status.HTTP_200_OK
            return existing

    new_row = Detection(
        device_id=payload.device_id,
        classroom_id=payload.classroom_id,
        detection_type=payload.detection_type,
        student_ids=payload.student_ids,
        payload=payload.payload,
        detected_at=payload.detected_at,
        idempotency_key=idem_key,
        source_ip=request.client.host if request.client else None,
    )

    session.add(new_row)
    try:
        await session.commit()
    except Exception:
        await session.rollback()
        raise

    await session.refresh(new_row)
    return new_row
