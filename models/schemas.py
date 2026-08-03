"""
Anaadya Studio — Pydantic Request & Response Models
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class ImageType(str, Enum):
    catalog = "catalog"
    model = "model"
    dimension = "dimension"


class ApprovalStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class RetryAction(str, Enum):
    edit_prompt = "edit_prompt"
    regenerate_as_is = "regenerate_as_is"


# ── Request Models ────────────────────────────────────────────────

class BuildPromptRequest(BaseModel):
    image_type: ImageType
    product_name: str
    product_type: str
    width_cm: Optional[float] = None
    length_cm: Optional[float] = None
    occasion: Optional[str] = None
    rotation_slot: Optional[str] = None
    additional_instructions: Optional[str] = Field(None, max_length=500)


class GenerateRequest(BaseModel):
    prompt: str = Field(..., max_length=4000)
    image_type: ImageType
    product_name: str
    prompt_approved: bool


class ApproveRequest(BaseModel):
    selected_variation_id: int = Field(..., ge=1, le=2)
    checklist_complete: bool
    flags_acknowledged: bool


class RejectRequest(BaseModel):
    rejection_reason: Optional[str] = None
    retry_action: RetryAction


class DownloadConfirmRequest(BaseModel):
    user_note: Optional[str] = Field(None, max_length=500)


class UpdateRotationRequest(BaseModel):
    used_slot: str


# ── Response Models ───────────────────────────────────────────────

class ValidationError(BaseModel):
    field: str
    code: str
    user_message: str


class ValidateResponse(BaseModel):
    valid: bool
    session_token: Optional[str] = None
    gate_status: Optional[str] = None
    image_resolution: Optional[dict] = None
    warnings: List[str] = []
    errors: List[ValidationError] = []


class BuildPromptResponse(BaseModel):
    prompt: str
    prompt_length: int
    warnings: List[dict] = []
    gate_status: str


class VariationItem(BaseModel):
    variation_id: int
    review_url: str
    cloudinary_public_id: str


class SystemFlag(BaseModel):
    flag_id: str
    severity: str
    message: str


class GenerateResponse(BaseModel):
    variations: List[VariationItem]
    system_flags: List[SystemFlag] = []
    attempt_number: int
    gate_status: str


class ApproveResponse(BaseModel):
    download_url: str
    download_url_expires_at: str
    file_name: str
    cloudinary_path: str
    gate_status: str


class RejectResponse(BaseModel):
    logged: bool
    attempt_number: int
    gate_status: str
    message: str


class DownloadConfirmResponse(BaseModel):
    log_id: str
    confirmed: bool
    gate_status: str
    rotation_updated: bool


class SlotDetails(BaseModel):
    slot: str
    complexion: str
    outfit: str
    hairstyle: str


class RotationSuggestResponse(BaseModel):
    suggested_slot: str
    slot_details: SlotDetails
    last_5_slots: List[str]
    last_5_hairstyles: List[str]
    all_slots: List[SlotDetails]


class LogEntry(BaseModel):
    log_id: str
    product_name: str
    product_type: str
    image_type: str
    date: str
    rotation_slot: Optional[str] = None
    complexion: Optional[str] = None
    outfit: Optional[str] = None
    hairstyle: Optional[str] = None
    occasion: Optional[str] = None
    dimensions: Optional[dict] = None
    tool_used: str
    attempts: int
    approval_status: str
    cloudinary_url: Optional[str] = None
    download_confirmed: bool = False
    user_note: Optional[str] = None


class LogResponse(BaseModel):
    total: int
    entries: List[LogEntry]


class HealthResponse(BaseModel):
    status: str
    version: str
    environment: str
