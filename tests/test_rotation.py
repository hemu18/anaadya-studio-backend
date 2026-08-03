"""
Test Suite — Rotation Engine
"""
import pytest
from services.rotation_engine import RotationEngine


def fresh_engine():
    """Create a fresh rotation engine for each test."""
    return RotationEngine()


# TC-07: Sequential rotation — no repeat in last 5
def test_sequential_no_repeat_in_last_5():
    engine = fresh_engine()
    used_slots = []

    for i in range(6):
        suggestion = engine.suggest_next_slot()
        slot = suggestion["suggested_slot"]
        used_slots.append(slot)
        engine.update_state(slot)

    # Verify last 5 slots are unique
    last_5 = used_slots[-5:]
    assert len(set(last_5)) == 5, f"Slots repeated in last 5: {last_5}"


# TC-08: All 10 slots cycle correctly
def test_all_slots_cycle():
    engine = fresh_engine()
    used = set()

    for i in range(10):
        suggestion = engine.suggest_next_slot()
        slot = suggestion["suggested_slot"]
        used.add(slot)
        engine.update_state(slot)

    assert len(used) == 10, f"Only {len(used)} unique slots used"


# TC-09: Slot state updates correctly
def test_state_updates_correctly():
    engine = fresh_engine()
    engine.update_state("C")
    state = engine.get_state()
    assert "C" in state["last_5_slots"]
    assert state["current_slot"] == "C"


# TC-10: Suggestion returns full slot details
def test_suggestion_has_full_details():
    engine = fresh_engine()
    suggestion = engine.suggest_next_slot()
    details = suggestion["slot_details"]
    assert "complexion" in details
    assert "outfit" in details
    assert "hairstyle" in details


# TC-11: Get slot details by letter
def test_get_slot_details():
    engine = fresh_engine()
    details = engine.get_slot_details("A")
    assert details is not None
    assert details["slot"] == "A"
    assert details["complexion"] == "Medium"


# TC-12: Last 5 hairstyles tracked
def test_hairstyles_tracked():
    engine = fresh_engine()
    for slot in ["A", "B", "C"]:
        engine.update_state(slot)
    state = engine.get_state()
    assert len(state["last_5_hairstyles"]) == 3


# TC-13: All slots returned in suggestion
def test_all_slots_in_suggestion():
    engine = fresh_engine()
    suggestion = engine.suggest_next_slot()
    assert len(suggestion["all_slots"]) == 10


# TC-14: Invalid slot gracefully handled
def test_invalid_slot_handled():
    engine = fresh_engine()
    # Should not raise
    engine.update_state("Z")  # Z doesn't exist
    state = engine.get_state()
    # State should remain clean
    assert isinstance(state, dict)


# TC-15: Last 5 list never exceeds 5
def test_last_5_never_exceeds_5():
    engine = fresh_engine()
    slots = ["A", "B", "C", "D", "E", "F", "G"]
    for slot in slots:
        engine.update_state(slot)
    state = engine.get_state()
    assert len(state["last_5_slots"]) <= 5
