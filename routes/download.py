"""
POST /api/download-confirm — HITL Stage 5 (Downloaded)
"""
from fastapi import APIRouter, Header, HTTPException
from models.schemas import DownloadConfirmRequest, DownloadConfirmResponse
from services.hitl_validator import hitl, GateStatus
from services.log_manager import log_manager
from services.rotation_engine import rotation_engine
from routes._image_store import image_store

router = APIRouter()


@router.post("/download-confirm", response_model=DownloadConfirmResponse)
async def confirm_download(
    request: DownloadConfirmRequest,
    x_session_token: str = Header(...),
):
    """
    HITL Gate 5 — DOWNLOADED
    Confirms download, finalises log entry, updates rotation state for model images.
    """
    session = hitl.validate_gate(x_session_token, GateStatus.DOWNLOADED)
    log_id = session.get("log_id")
    session_data = image_store.get(x_session_token, {})
    image_type = session_data.get("image_type", "catalog")
    rotation_slot = session_data.get("rotation_slot")

    # Finalise log entry
    rotation_updated = False
    if log_id:
        log_manager.update_entry(
            log_id,
            download_confirmed=True,
            user_note=request.user_note,
            approval_status="approved",
        )

    # Update rotation state for model images
    if image_type == "model" and rotation_slot:
        rotation_engine.update_state(rotation_slot)
        rotation_updated = True

    # Advance to final gate
    hitl.advance_gate(x_session_token, GateStatus.DOWNLOADED)

    return DownloadConfirmResponse(
        log_id=log_id or "unknown",
        confirmed=True,
        gate_status=GateStatus.DOWNLOADED,
        rotation_updated=rotation_updated,
    )
