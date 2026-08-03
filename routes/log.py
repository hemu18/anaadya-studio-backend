"""
GET /api/log        — Get generation log
GET /api/log/export — Export log as CSV
GET /api/health     — Health check
"""
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from typing import Optional
from io import BytesIO
from services.log_manager import log_manager
from models.schemas import LogResponse, HealthResponse
from config.settings import settings

router = APIRouter()


@router.get("/log", response_model=LogResponse)
async def get_log(
    image_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=10000),
    offset: int = Query(0, ge=0),
):
    """Return generation log with optional filters."""
    result = log_manager.get_entries(
        image_type=image_type,
        status=status,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
        offset=offset,
    )
    return LogResponse(
        total=result["total"],
        entries=result["entries"],
    )


@router.get("/log/export")
async def export_log(
    image_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
):
    """Export log as downloadable CSV."""
    csv_bytes = log_manager.export_csv(
        image_type=image_type,
        status=status,
    )

    from datetime import datetime
    filename = f"anaadya-log-{datetime.utcnow().strftime('%Y%m%d')}.csv"

    return StreamingResponse(
        BytesIO(csv_bytes),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="ok",
        version="1.0.0",
        environment=settings.APP_ENV,
    )
