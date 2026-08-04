"""
GET /api/job/{job_id} - Poll job status
"""
from fastapi import APIRouter, Header, HTTPException
from services.job_store import get_job, JobStatus, get_all_steps_for_type, get_step_message

router = APIRouter()


@router.get("/job/{job_id}")
async def get_job_status(job_id: str, x_session_token: str = Header(...)):
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail={"code": "JOB_NOT_FOUND", "user_message": "Job not found. Please try again."})

    if job["session_token"] != x_session_token:
        raise HTTPException(status_code=403, detail={"code": "UNAUTHORIZED", "user_message": "Not authorized."})

    image_type = job.get("image_type", "catalog")
    all_steps = get_all_steps_for_type(image_type)
    completed = job.get("steps_completed", [])
    current = job.get("current_step")
    job_status = job["status"]

    step_statuses = []
    for step in all_steps:
        if step in completed and step != current:
            state = "complete"
        elif step == current:
            state = "active" if job_status == JobStatus.PROCESSING else "complete"
        else:
            state = "pending"
        step_statuses.append({"step": step, "message": get_step_message(step), "state": state})

    response = {
        "job_id": job_id,
        "status": job_status,
        "current_step": current,
        "current_step_message": get_step_message(current) if current else "",
        "steps": step_statuses,
        "image_type": image_type,
        "product_name": job.get("product_name"),
    }

    if job_status == JobStatus.COMPLETE:
        response["variations"] = job.get("variations", [])
        response["system_flags"] = job.get("system_flags", [])
        response["gate_status"] = job.get("gate_status")
        response["attempt_number"] = job.get("attempt_number", 1)

    if job_status == JobStatus.FAILED:
        error_msg = job.get("error_message", "")
        response["user_message"] = "Image could not be generated. Please adjust description." if "CONTENT_POLICY" in error_msg else "Image generation failed. Please try again."

    return response
