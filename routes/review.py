"""
POST /api/approve — HITL Stage 4 (Output Reviewed + Approved)
POST /api/reject  — Log rejection and return to generation
"""
from fastapi import APIRouter, Header, HTTPException
from datetime import datetime, timedelta
from models.schemas import ApproveRequest, ApproveResponse, RejectRequest, RejectResponse
from services.hitl_validator import hitl, GateStatus
from services.cloudinary_service import cloudinary_service
from services.log_manager import log_manager
from routes._image_store import image_store, generation_store

router = APIRouter()


@router.post("/approve", response_model=ApproveResponse)
async def approve_image(
    request: ApproveRequest,
    x_session_token: str = Header(...),
):
    """
    HITL Gate 4 — OUTPUT REVIEWED → APPROVED
    Validates checklist completion, generates clean signed download URL.
    """
    # Enforce checklist and flags
    if not request.checklist_complete:
        raise HTTPException(status_code=400, detail={
            "code": "CHECKLIST_INCOMPLETE",
            "user_message": "Please complete all checklist items before approving.",
        })

    if not request.flags_acknowledged:
        raise HTTPException(status_code=400, detail={
            "code": "FLAGS_NOT_ACKNOWLEDGED",
            "user_message": "Please acknowledge all system flags before approving.",
        })

    # Validate gate — must be at GENERATED
    session = hitl.get_session(x_session_token)
    if session["gate_status"] not in (GateStatus.GENERATED, GateStatus.OUTPUT_REVIEWED):
        raise HTTPException(status_code=403, detail={
            "code": "GATE_VIOLATION",
            "user_message": "Cannot approve at this stage. Please generate first.",
        })

    # Get selected variation data
    var_key = f"{x_session_token}_v{request.selected_variation_id}"
    var_data = generation_store.get(var_key)

    if not var_data:
        raise HTTPException(status_code=400, detail={
            "code": "VARIATION_NOT_FOUND",
            "user_message": "Selected image not found. Please regenerate.",
        })

    session_data = image_store.get(x_session_token, {})
    product_name = session_data.get("product_name", "product")
    image_type = session_data.get("image_type", "catalog")
    rotation_slot = session_data.get("rotation_slot")
    log_id = session.get("log_id")

    try:
        # Upload clean version (no watermark) to approved folder
        approved_result = cloudinary_service.upload_approved_image(
            image_bytes=var_data["image_bytes"],
            product_name=product_name,
            image_type=image_type,
            rotation_slot=rotation_slot,
        )

        # Generate signed download URL
        download_url = cloudinary_service.get_signed_download_url(
            public_id=approved_result["public_id"],
            expires_in_seconds=3600,
        )

        file_name = cloudinary_service.generate_file_name(
            product_name=product_name,
            image_type=image_type,
            rotation_slot=rotation_slot,
        )

        expires_at = (datetime.utcnow() + timedelta(hours=1)).isoformat() + "Z"

        # Update log entry
        if log_id:
            log_manager.update_entry(
                log_id,
                approval_status="approved",
                cloudinary_url=approved_result["public_id"],
            )

        # Store approved info in session for download confirm
        hitl.advance_gate(
            x_session_token,
            GateStatus.APPROVED,
            cloudinary_public_id=approved_result["public_id"],
        )
        image_store[x_session_token]["approved_public_id"] = approved_result["public_id"]
        image_store[x_session_token]["file_name"] = file_name

        return ApproveResponse(
            download_url=download_url,
            download_url_expires_at=expires_at,
            file_name=file_name,
            cloudinary_path=approved_result["folder"],
            gate_status=GateStatus.APPROVED,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail={
            "code": "APPROVAL_FAILED",
            "user_message": "Approval processing failed. Please try again.",
        })


@router.post("/reject", response_model=RejectResponse)
async def reject_image(
    request: RejectRequest,
    x_session_token: str = Header(...),
):
    """
    Log rejection and prepare for retry.
    Rejected images are NOT saved — only logged per SOP.
    """
    session = hitl.get_session(x_session_token)
    log_id = session.get("log_id")

    # Get current attempt number
    attempt_number = 1
    if log_id:
        entries = log_manager.get_entries(limit=1000)
        for e in entries.get("entries", []):
            if e.get("log_id") == log_id:
                attempt_number = e.get("attempts", 1)
                break

    # Log rejection (image discarded — not saved per SOP decision)
    if log_id:
        log_manager.update_entry(
            log_id,
            approval_status="rejected",
        )

    # Reset gate to PROMPT_APPROVED so user can regenerate
    hitl.advance_gate(x_session_token, GateStatus.GENERATED)

    return RejectResponse(
        logged=True,
        attempt_number=attempt_number,
        gate_status=GateStatus.GENERATED,
        message="Rejection logged. You can edit the prompt or regenerate.",
    )
