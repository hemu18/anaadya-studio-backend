"""
POST /api/generate - Composite pipeline for 100% exact jewellery preservation
"""
from fastapi import APIRouter, Header, HTTPException
from models.schemas import GenerateRequest, GenerateResponse, VariationItem, SystemFlag
from services.hitl_validator import hitl, GateStatus
from services.openai_service import openai_service
from services.catalog_pipeline import catalog_pipeline
from services.model_pipeline import model_pipeline
from services.cloudinary_service import cloudinary_service
from services.guardrail_engine import guardrail_engine
from services.log_manager import log_manager
from routes._image_store import image_store, generation_store

router = APIRouter()


@router.post("/generate", response_model=GenerateResponse)
async def generate_image(request: GenerateRequest, x_session_token: str = Header(...)):
    if not request.prompt_approved:
        raise HTTPException(status_code=400, detail={"code": "PROMPT_NOT_APPROVED", "user_message": "Please approve the prompt before generating."})

    session = hitl.get_session(x_session_token)
    current_gate = session["gate_status"]
    if current_gate not in (GateStatus.PROMPT_BUILT, GateStatus.PROMPT_APPROVED, GateStatus.GENERATED):
        raise HTTPException(status_code=403, detail={"code": "GATE_VIOLATION", "user_message": "Something went wrong. Please start again."})

    session_data = image_store.get(x_session_token, {})
    product_name = session_data.get("product_name", request.product_name)
    image_type = session_data.get("image_type", request.image_type)
    product_type = session_data.get("product_type", "Earrings")
    rotation_slot = session_data.get("rotation_slot", "A")
    slot_details = session_data.get("slot_details", {})
    original_image_bytes = session_data.get("bytes")
    original_content_type = session_data.get("content_type", "image/jpeg")
    width_cm = session_data.get("width_cm")
    height_cm = session_data.get("length_cm")
    occasion = session_data.get("occasion", "Festive")

    log_id = session.get("log_id")
    if not log_id:
        log_id = log_manager.create_entry(
            session_token=x_session_token,
            product_name=product_name,
            product_type=product_type,
            image_type=image_type,
            rotation_slot=rotation_slot if image_type == "model" else None,
            complexion=slot_details.get("complexion") if slot_details else None,
            outfit=slot_details.get("outfit") if slot_details else None,
            hairstyle=slot_details.get("hairstyle") if slot_details else None,
            occasion=occasion,
            width_cm=width_cm,
            length_cm=height_cm,
        )
        hitl.advance_gate(x_session_token, GateStatus.GENERATED, log_id=log_id)
    else:
        log_manager.increment_attempts(log_id)

    try:
        if image_type == "catalog":
            raw_variations = await catalog_pipeline.generate(jewellery_bytes=original_image_bytes, product_type=product_type, content_type=original_content_type, width_cm=width_cm, height_cm=height_cm)
        elif image_type == "model":
            raw_variations = await model_pipeline.generate(jewellery_bytes=original_image_bytes, product_type=product_type, rotation_slot=rotation_slot or "A", occasion=occasion, content_type=original_content_type, width_cm=width_cm, height_cm=height_cm)
        elif image_type == "dimension":
            raw_variations = await openai_service.generate_variations(prompt=request.prompt, image_type=image_type, image_bytes=original_image_bytes, content_type=original_content_type)
        else:
            raise Exception(f"Unknown image type: {image_type}")

        uploaded_variations = []
        all_flags = []

        for var in raw_variations:
            image_bytes = var["image_bytes"]
            flags = guardrail_engine.check_output_flags(image_bytes)
            for flag in flags:
                if flag not in all_flags:
                    all_flags.append(flag)
            upload_result = cloudinary_service.upload_review_image(image_bytes=image_bytes, product_name=product_name, image_type=image_type, variation_idx=var["variation_index"])
            uploaded_variations.append(VariationItem(variation_id=var["variation_index"], review_url=upload_result["review_url"], cloudinary_public_id=upload_result["public_id"]))
            gen_key = f"{x_session_token}_v{var['variation_index']}"
            generation_store[gen_key] = {"image_bytes": image_bytes, "public_id": upload_result["public_id"], "review_url": upload_result["review_url"]}

        hitl.advance_gate(x_session_token, GateStatus.GENERATED, log_id=log_id)

        attempt_number = 1
        entries = log_manager.get_entries(limit=100)
        for e in entries.get("entries", []):
            if e.get("log_id") == log_id:
                attempt_number = e.get("attempts", 1)
                break

        return GenerateResponse(variations=uploaded_variations, system_flags=[SystemFlag(**f) for f in all_flags], attempt_number=attempt_number, gate_status=GateStatus.GENERATED)

    except Exception as e:
        error_msg = str(e)
        if log_id:
            log_manager.update_entry(log_id, approval_status="rejected")
        if "CONTENT_POLICY" in error_msg:
            raise HTTPException(status_code=400, detail={"code": "CONTENT_POLICY", "user_message": "Image could not be generated. Please adjust description and try again."})
        raise HTTPException(status_code=500, detail={"code": "GENERATION_FAILED", "user_message": "Image generation failed. Please try again.", "detail": error_msg})
