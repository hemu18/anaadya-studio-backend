"""
POST /api/build-prompt — Build generation prompt
"""
from fastapi import APIRouter, Header, HTTPException
from models.schemas import BuildPromptRequest, BuildPromptResponse
from services.hitl_validator import hitl, GateStatus
from services.guardrail_engine import guardrail_engine
from services.rotation_engine import rotation_engine
from config.prompts import build_prompt

router = APIRouter()


@router.post("/build-prompt", response_model=BuildPromptResponse)
async def build_prompt_endpoint(
    request: BuildPromptRequest,
    x_session_token: str = Header(...),
):
    """
    Build and return the generation prompt for user review.
    Advances gate to PROMPT_BUILT.
    """
    # Validate gate
    hitl.validate_gate(x_session_token, GateStatus.PROMPT_BUILT)

    warnings = []

    # Get slot details if model image
    slot_details = None
    if request.rotation_slot and request.image_type == "model":
        slot_details = rotation_engine.get_slot_details(request.rotation_slot)

    # Scan additional instructions for violations
    additional = request.additional_instructions or ""
    if additional:
        scan_result = guardrail_engine.scan_prompt(additional)
        if scan_result["violations_found"]:
            additional = scan_result["sanitised_text"]
            warnings.append({
                "code": "CONTENT_REMOVED",
                "message": scan_result["warning_message"],
            })

    # Build the prompt
    prompt = build_prompt(
        image_type=request.image_type,
        product_type=request.product_type,
        product_name=request.product_name,
        width_cm=request.width_cm,
        length_cm=request.length_cm,
        complexion=slot_details["complexion"] if slot_details else None,
        outfit=slot_details["outfit"] if slot_details else None,
        hairstyle=slot_details["hairstyle"] if slot_details else None,
        occasion=request.occasion,
        additional_instructions=additional,
    )

    if len(prompt) > 3500:
        warnings.append({
            "code": "PROMPT_LONG",
            "message": "Prompt is near the character limit.",
        })

    # Advance gate
    hitl.advance_gate(x_session_token, GateStatus.PROMPT_BUILT)

    # Store rotation slot in session for later use
    from routes._image_store import image_store
    if x_session_token in image_store:
        image_store[x_session_token]["rotation_slot"] = request.rotation_slot
        image_store[x_session_token]["slot_details"] = slot_details

    return BuildPromptResponse(
        prompt=prompt,
        prompt_length=len(prompt),
        warnings=warnings,
        gate_status=GateStatus.PROMPT_BUILT,
    )
