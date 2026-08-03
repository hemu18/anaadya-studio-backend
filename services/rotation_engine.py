"""
Anaadya Studio — Rotation Engine
Manages model style rotation per SOP v1.1 Section 4
"""
import json
from datetime import datetime
from config.rotation_matrix import ROTATION_MATRIX, SLOT_MAP


class RotationEngine:
    """
    Manages rotation state in-memory for V1.
    V2: persist to Cloudinary or database.
    """

    def __init__(self):
        self._state = {
            "current_slot": "A",
            "last_5_slots": [],
            "last_5_hairstyles": [],
            "last_updated": datetime.utcnow().isoformat() + "Z",
        }

    def suggest_next_slot(self) -> dict:
        """Suggest the next rotation slot, avoiding last 5 used."""
        last_5 = self._state.get("last_5_slots", [])
        current = self._state.get("current_slot", "A")

        all_slot_letters = [s["slot"] for s in ROTATION_MATRIX]

        try:
            current_idx = all_slot_letters.index(current)
        except ValueError:
            current_idx = 0

        # Find next available slot not in last 5
        suggested = None
        for i in range(1, len(ROTATION_MATRIX) + 1):
            next_idx = (current_idx + i) % len(ROTATION_MATRIX)
            candidate = ROTATION_MATRIX[next_idx]
            if candidate["slot"] not in last_5:
                suggested = candidate
                break

        # Fallback: if all used, restart from beginning
        if not suggested:
            suggested = ROTATION_MATRIX[0]

        return {
            "suggested_slot": suggested["slot"],
            "slot_details": suggested,
            "last_5_slots": last_5,
            "last_5_hairstyles": self._state.get("last_5_hairstyles", []),
            "all_slots": ROTATION_MATRIX,
        }

    def get_slot_details(self, slot_letter: str) -> dict:
        """Get details for a specific slot letter."""
        return SLOT_MAP.get(slot_letter)

    def update_state(self, used_slot: str):
        """Update rotation state after a model image is approved and downloaded."""
        slot_details = SLOT_MAP.get(used_slot)
        if not slot_details:
            return

        last_5_slots = list(self._state.get("last_5_slots", []))
        last_5_slots.append(used_slot)
        if len(last_5_slots) > 5:
            last_5_slots = last_5_slots[-5:]

        last_5_hairstyles = list(self._state.get("last_5_hairstyles", []))
        last_5_hairstyles.append(slot_details["hairstyle"])
        if len(last_5_hairstyles) > 5:
            last_5_hairstyles = last_5_hairstyles[-5:]

        self._state = {
            "current_slot": used_slot,
            "last_5_slots": last_5_slots,
            "last_5_hairstyles": last_5_hairstyles,
            "last_updated": datetime.utcnow().isoformat() + "Z",
        }

    def get_state(self) -> dict:
        return self._state


# Singleton instance
rotation_engine = RotationEngine()
