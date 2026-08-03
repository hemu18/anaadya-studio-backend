"""
GET  /api/rotation/suggest — Get next rotation slot suggestion
POST /api/rotation/update  — Update rotation state after confirmed use
"""
from fastapi import APIRouter
from services.rotation_engine import rotation_engine
from models.schemas import RotationSuggestResponse, SlotDetails, UpdateRotationRequest

router = APIRouter()


@router.get("/rotation/suggest", response_model=RotationSuggestResponse)
async def suggest_rotation():
    """Return the next suggested rotation slot."""
    suggestion = rotation_engine.suggest_next_slot()

    return RotationSuggestResponse(
        suggested_slot=suggestion["suggested_slot"],
        slot_details=SlotDetails(**suggestion["slot_details"]),
        last_5_slots=suggestion["last_5_slots"],
        last_5_hairstyles=suggestion["last_5_hairstyles"],
        all_slots=[SlotDetails(**s) for s in suggestion["all_slots"]],
    )


@router.post("/rotation/update")
async def update_rotation(request: UpdateRotationRequest):
    """Manually update rotation state (called by download-confirm internally)."""
    rotation_engine.update_state(request.used_slot)
    return {"updated": True, "used_slot": request.used_slot}
