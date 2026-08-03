"""
Test Suite — HITL Gate Validator
Tests all gate enforcement rules
"""
import pytest
from fastapi import HTTPException
from services.hitl_validator import HITLValidator, GateStatus


def fresh_validator():
    return HITLValidator()


# TC-05: Gate violation — skip input validation
def test_gate_violation_skip_input():
    v = fresh_validator()
    token = v.create_session()
    with pytest.raises(HTTPException) as exc:
        v.validate_gate(token, GateStatus.GENERATED)
    assert exc.value.status_code == 403


# TC-06: Gate violation — skip approval
def test_gate_violation_skip_approval():
    v = fresh_validator()
    token = v.create_session()
    with pytest.raises(HTTPException) as exc:
        v.validate_gate(token, GateStatus.DOWNLOADED)
    assert exc.value.status_code == 403


# TC-07: Valid gate progression
def test_valid_gate_progression():
    v = fresh_validator()
    token = v.create_session()

    # Advance through all gates in order
    v.advance_gate(token, GateStatus.INPUT_VALIDATED)
    session = v.get_session(token)
    assert session["gate_status"] == GateStatus.INPUT_VALIDATED

    v.validate_gate(token, GateStatus.PROMPT_BUILT)
    v.advance_gate(token, GateStatus.PROMPT_BUILT)

    v.validate_gate(token, GateStatus.PROMPT_APPROVED)
    v.advance_gate(token, GateStatus.PROMPT_APPROVED)

    v.validate_gate(token, GateStatus.GENERATED)
    v.advance_gate(token, GateStatus.GENERATED)

    session = v.get_session(token)
    assert session["gate_status"] == GateStatus.GENERATED


# TC-08: Session not found raises 403
def test_session_not_found():
    v = fresh_validator()
    with pytest.raises(HTTPException) as exc:
        v.validate_gate("nonexistent-token", GateStatus.INPUT_VALIDATED)
    assert exc.value.status_code == 403


# TC-09: New session starts at INIT
def test_new_session_starts_at_init():
    v = fresh_validator()
    token = v.create_session()
    status = v.get_gate_status(token)
    assert status == GateStatus.INIT


# TC-10: Session data stored correctly
def test_session_data_stored():
    v = fresh_validator()
    token = v.create_session()
    v.advance_gate(token, GateStatus.INPUT_VALIDATED, product_name="Test Earring")
    session = v.get_session(token)
    assert session["product_name"] == "Test Earring"


# TC-11: Cannot go backwards in gate
def test_cannot_go_backwards():
    v = fresh_validator()
    token = v.create_session()
    v.advance_gate(token, GateStatus.INPUT_VALIDATED)
    v.advance_gate(token, GateStatus.PROMPT_BUILT)

    # Try to validate INPUT_VALIDATED gate again (going backward)
    with pytest.raises(HTTPException):
        v.validate_gate(token, GateStatus.INPUT_VALIDATED)


# TC-12: Multiple sessions independent
def test_multiple_sessions_independent():
    v = fresh_validator()
    token1 = v.create_session()
    token2 = v.create_session()

    v.advance_gate(token1, GateStatus.INPUT_VALIDATED)

    # token2 should still be at INIT
    status2 = v.get_gate_status(token2)
    assert status2 == GateStatus.INIT

    # token1 should be at INPUT_VALIDATED
    status1 = v.get_gate_status(token1)
    assert status1 == GateStatus.INPUT_VALIDATED
