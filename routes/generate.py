"""
POST /api/generate - Returns job_id immediately, runs generation in background
"""
from fastapi import APIRouter, Header, HTTPException, BackgroundTasks
from services.hitl_validator import hitl, GateStatus
from services.openai_service import openai_service
from services.catalog_pipeline import catalog_pipeline
from services.model_pipeline import model_pipeline
from services.cloudinary_service import cloudinary_service
from services.guardrail_engine import guardrail_engine
from services.log_manager import log_manager
from services.job_store import create_job, update_job_step, complete_job, fail_job, JobStatus, JobStep
from routes._image_store import image_store, generation_store
from models.schemas import GenerateRequest

router = APIRouter()


async def run_generation_job(job_id: str, session_token: str, prompt: str, session_data: dict, log_id: str):
    image_type = session_data.get("image_type", "catalog")
    product_name = session_data.get("product_name", "Product")
    product_type = session_data.get("product_type", "Earrings")
    rotation_slot = session_data.get("rotation_slot", "A")
    original_image_bytes = session_data.get("bytes")
    original_content_type = session_data.get("content_type", "image/jpeg")
    width_cm = session_data.get("width_cm")
    height_cm = session_data.get("length_cm")
    occasion = session_data.get("occasion", "Festive")

    try:
        update_job_step(job_id, JobStep.REMOVING_BACKGROUND)

        if image_type == "catalog":
            update_job_step(job_id, JobStep.GENERATING_SCENE)
            raw_variations = await catalog_pipeline.generate(jewellery_bytes=original_image_bytes, product_type=product_type, content_type=original_content_type, width_cm=width_cm, height_cm=height_cm)
        elif image_type == "model":
            update_job_step(job_id, JobStep.GENERATING_MODEL)
            raw_variations = await model_pipeline.generate(jewellery_bytes=original_image_bytes, product_type=product_type, rotation_slot=rotation_slot or "A", occasion=occasion, content_type=original_content_type, width_cm=width_cm, height_cm=height_cm)
        else:
            update_job_step(job_id, JobStep.GENERATING_SCENE)
            raw_variations = await openai_service.generate_variations(prompt=prompt, image_type=image_type, image_bytes=original_image_bytes, content_type=original_content_type)

        update_job_step(job_id, JobStep.COMPOSITING)
        update_job_step(job_id, JobStep.SAVING)

        uploaded_variations = []
        all_flags = []

        for var in raw_variations:
            image_bytes = var["image_bytes"]
            flags = guardrail_engine.check_output_flags(image_bytes)
            for flag in flags:
                if flag not in all_flags:
                    all_flags.append(flag)
            upload_result = cloudinary_service.upload_review_image(image_bytes=image_bytes, product_name=product_name, image_type=image_type, variation_idx=var["variation_index"])
            uploaded_variations.append({"variation_id": var["variation_index"], "review_url": upload_result["review_url"], "cloudinary_public_id": upload_result["public_id"]})
            gen_key = f"{session_token}_v{var['variation_index']}"
            generation_store[gen_key] = {"image_bytes": image_bytes, "public_id": upload_result["public_id"], "review_url": upload_result["review_url"]}

        hitl.advance_gate(session_token, GateStatus.GENERATED, log_id=log_id)

        attempt_number = 1
        entries = log_manager.get_entries(limit=100)
        for e in entries.get("entries", []):
            if e.get("log_id") == log_id:
                attempt_number = e.get("attempts", 1)
                break

        complete_job(job_id=job_id, variations=uploaded_variations, system_flags=all_flags, gate_status=GateStatus.GENERATED, attempt_number=attempt_number)

    except Exception as e:
        import traceback
        error_msg = str(e)
        tb = traceback.format_exc()
        print(f"[Job {job_id}] Failed: {error_msg}")
        print(f"[Job {job_id}] Traceback: {tb}")
        if log_id:
            log_manager.update_entry(log_id, approval_status="rejected")
        fail_job(job_id, error_msg)


@router.post("/generate")
async def generate_image(request: GenerateRequest, background_tasks: BackgroundTasks, x_session_token: str = Header(...)):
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
    rotation_slot = session_data.get("rotation_slot")
    slot_details = session_data.get("slot_details", {})
    width_cm = session_data.get("width_cm")
    height_cm = session_data.get("length_cm")
    occasion = session_data.get("occasion", "Festive")

    log_id = session.get("log_id")
    if not log_id:
        log_id = log_manager.create_entry(session_token=x_session_token, product_name=product_name, product_type=product_type, image_type=image_type, rotation_slot=rotation_slot if image_type == "model" else None, complexion=slot_details.get("complexion") if slot_details else None, outfit=slot_details.get("outfit") if slot_details else None, hairstyle=slot_details.get("hairstyle") if slot_details else None, occasion=occasion, width_cm=width_cm, length_cm=height_cm)
        hitl.advance_gate(x_session_token, GateStatus.GENERATED, log_id=log_id)
    else:
        log_manager.increment_attempts(log_id)

    job_id = create_job(x_session_token, image_type, product_name)
    background_tasks.add_task(run_generation_job, job_id=job_id, session_token=x_session_token, prompt=request.prompt, session_data=session_data, log_id=log_id)

    return {"job_id": job_id, "status": "queued", "message": "Generation started."}
