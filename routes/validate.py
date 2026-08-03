"""
POST /api/validate — Input Gate (HITL Stage 1)
"""
from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import JSONResponse
from typing import Optional
from services.guardrail_engine import guardrail_engine
from services.hitl_validator import hitl, GateStatus

router = APIRouter()


@router.post("/validate")
async def validate_input(
    image: UploadFile = File(...),
    image_type: str = Form(...),
    product_name: str = Form(...),
    product_type: str = Form(...),
    width_cm: Optional[float] = Form(None),
    length_cm: Optional[float] = Form(None),
    occasion: Optional[str] = Form(None),
):
    """
    HITL Gate 1 — INPUT GATE
    Validates uploaded image and product details before any generation.
    Creates session token on success.
    """
    # Read image bytes
    image_bytes = await image.read()
    content_type = image.content_type or "image/jpeg"

    # Run image guardrails
    img_result = guardrail_engine.validate_image(image_bytes, content_type)
    if not img_result["valid"]:
        return JSONResponse(
            status_code=400,
            content={
                "valid": False,
                "errors": img_result["errors"],
                "user_message": img_result["errors"][0]["user_message"] if img_result["errors"] else "Invalid image",
            }
        )

    # Run field guardrails
    field_errors = guardrail_engine.validate_fields(
        image_type, product_name, product_type, width_cm, length_cm, occasion
    )
    if field_errors:
        return JSONResponse(
            status_code=400,
            content={
                "valid": False,
                "errors": field_errors,
                "user_message": field_errors[0]["user_message"],
            }
        )

    # Store image in session context (in-memory for V1)
    # Create session and advance gate
    session_token = hitl.create_session()
    hitl.advance_gate(
        session_token,
        GateStatus.INPUT_VALIDATED,
        product_name=product_name,
        image_type=image_type,
    )

    # Store image bytes temporarily (in-memory)
    from routes._image_store import image_store
    image_store[session_token] = {
        "bytes": image_bytes,
        "content_type": content_type,
        "product_name": product_name,
        "product_type": product_type,
        "image_type": image_type,
        "width_cm": width_cm,
        "length_cm": length_cm,
        "occasion": occasion,
    }

    return {
        "valid": True,
        "session_token": session_token,
        "gate_status": GateStatus.INPUT_VALIDATED,
        "image_resolution": img_result["resolution"],
        "warnings": [],
        "errors": [],
    }
