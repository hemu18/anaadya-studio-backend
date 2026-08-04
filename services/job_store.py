"""
Anaadya Studio - Job Store
In-memory job state for background generation tasks
"""
import uuid
from datetime import datetime
from enum import Enum
from typing import Optional


class JobStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETE = "complete"
    FAILED = "failed"


class JobStep(str, Enum):
    RECEIVED = "received"
    REMOVING_BACKGROUND = "removing_background"
    GENERATING_SCENE = "generating_scene"
    GENERATING_MODEL = "generating_model"
    COMPOSITING = "compositing"
    SAVING = "saving"
    DONE = "done"


STEP_MESSAGES = {
    JobStep.RECEIVED: "Image received",
    JobStep.REMOVING_BACKGROUND: "Removing background from jewellery...",
    JobStep.GENERATING_SCENE: "Generating beautiful scene...",
    JobStep.GENERATING_MODEL: "Creating AI model...",
    JobStep.COMPOSITING: "Compositing your jewellery...",
    JobStep.SAVING: "Saving to your library...",
    JobStep.DONE: "Complete!",
}

_jobs: dict = {}


def create_job(session_token: str, image_type: str, product_name: str) -> str:
    job_id = str(uuid.uuid4())
    _jobs[job_id] = {
        "job_id": job_id,
        "session_token": session_token,
        "image_type": image_type,
        "product_name": product_name,
        "status": JobStatus.QUEUED,
        "current_step": JobStep.RECEIVED,
        "steps_completed": [JobStep.RECEIVED],
        "error_message": None,
        "variations": [],
        "system_flags": [],
        "gate_status": None,
        "attempt_number": 1,
        "created_at": datetime.utcnow().isoformat() + "Z",
        "updated_at": datetime.utcnow().isoformat() + "Z",
    }
    return job_id


def get_job(job_id: str) -> Optional[dict]:
    return _jobs.get(job_id)


def update_job_step(job_id: str, step: JobStep, status: JobStatus = JobStatus.PROCESSING):
    if job_id not in _jobs:
        return
    job = _jobs[job_id]
    job["current_step"] = step
    job["status"] = status
    if step not in job["steps_completed"]:
        job["steps_completed"].append(step)
    job["updated_at"] = datetime.utcnow().isoformat() + "Z"


def complete_job(job_id: str, variations: list, system_flags: list, gate_status: str, attempt_number: int):
    if job_id not in _jobs:
        return
    job = _jobs[job_id]
    job["status"] = JobStatus.COMPLETE
    job["current_step"] = JobStep.DONE
    if JobStep.DONE not in job["steps_completed"]:
        job["steps_completed"].append(JobStep.DONE)
    job["variations"] = variations
    job["system_flags"] = system_flags
    job["gate_status"] = gate_status
    job["attempt_number"] = attempt_number
    job["updated_at"] = datetime.utcnow().isoformat() + "Z"


def fail_job(job_id: str, error_message: str):
    if job_id not in _jobs:
        return
    job = _jobs[job_id]
    job["status"] = JobStatus.FAILED
    job["error_message"] = error_message
    job["updated_at"] = datetime.utcnow().isoformat() + "Z"


def get_all_steps_for_type(image_type: str) -> list:
    base = [JobStep.RECEIVED, JobStep.REMOVING_BACKGROUND]
    if image_type == "catalog":
        return base + [JobStep.GENERATING_SCENE, JobStep.COMPOSITING, JobStep.SAVING, JobStep.DONE]
    elif image_type == "model":
        return base + [JobStep.GENERATING_MODEL, JobStep.COMPOSITING, JobStep.SAVING, JobStep.DONE]
    return [JobStep.RECEIVED, JobStep.GENERATING_SCENE, JobStep.SAVING, JobStep.DONE]


def get_step_message(step) -> str:
    return STEP_MESSAGES.get(step, "Processing...")
