"""
Anaadya Studio — HITL Gate Validator
Enforces Human-In-The-Loop at every stage.
No stage can be skipped. Ever.
"""
import uuid
from datetime import datetime, timedelta
from enum import Enum
from fastapi import HTTPException
from config.settings import settings


class GateStatus(str, Enum):
    INIT = "INIT"
    INPUT_VALIDATED = "INPUT_VALIDATED"
    PROMPT_BUILT = "PROMPT_BUILT"
    PROMPT_APPROVED = "PROMPT_APPROVED"
    GENERATED = "GENERATED"
    OUTPUT_REVIEWED = "OUTPUT_REVIEWED"
    APPROVED = "APPROVED"
    DOWNLOADED = "DOWNLOADED"


# Gate sequence — each gate requires exactly the prior one
GATE_SEQUENCE = {
    GateStatus.INPUT_VALIDATED: GateStatus.INIT,
    GateStatus.PROMPT_BUILT: GateStatus.INPUT_VALIDATED,
    GateStatus.PROMPT_APPROVED: GateStatus.PROMPT_BUILT,
    GateStatus.GENERATED: GateStatus.PROMPT_APPROVED,
    GateStatus.OUTPUT_REVIEWED: GateStatus.GENERATED,
    GateStatus.APPROVED: GateStatus.OUTPUT_REVIEWED,
    GateStatus.DOWNLOADED: GateStatus.APPROVED,
}

# In-memory session store (V1)
# V2: replace with Redis
_sessions: dict = {}


class HITLValidator:

    def create_session(self) -> str:
        """Create a new session and return its token."""
        token = str(uuid.uuid4())
        _sessions[token] = {
            "gate_status": GateStatus.INIT,
            "created_at": datetime.utcnow(),
            "last_activity": datetime.utcnow(),
            "product_name": None,
            "image_type": None,
            "log_id": None,
            "selected_variation_id": None,
            "cloudinary_public_id": None,
            "rotation_slot_used": None,
        }
        return token

    def get_session(self, token: str) -> dict:
        """Get session data. Raises 403 if not found or expired."""
        if not token or token not in _sessions:
            self._log_incident(token, "SESSION_NOT_FOUND", None)
            raise HTTPException(status_code=403, detail={
                "code": "SESSION_NOT_FOUND",
                "user_message": "Session not found. Please start again.",
            })

        session = _sessions[token]

        # Check expiry
        expiry_hours = settings.SESSION_EXPIRY_HOURS
        if datetime.utcnow() - session["last_activity"] > timedelta(hours=expiry_hours):
            del _sessions[token]
            self._log_incident(token, "SESSION_EXPIRED", None)
            raise HTTPException(status_code=403, detail={
                "code": "SESSION_EXPIRED",
                "user_message": "Your session has expired. Please start again.",
            })

        return session

    def validate_gate(self, token: str, required_gate: GateStatus) -> dict:
        """
        Validate that the session is at the correct gate for the requested action.
        Raises 403 if the gate is out of sequence.
        """
        session = self.get_session(token)
        current = session["gate_status"]
        required_previous = GATE_SEQUENCE.get(required_gate)

        if current != required_previous:
            self._log_incident(token, "GATE_VIOLATION", required_gate, current)
            raise HTTPException(status_code=403, detail={
                "code": "GATE_VIOLATION",
                "user_message": "Something went wrong with the workflow. Please start again.",
                "current_gate": current,
                "required_gate": required_gate,
            })

        return session

    def advance_gate(self, token: str, new_gate: GateStatus, **updates):
        """Advance the session to the next gate and optionally update session data."""
        if token in _sessions:
            _sessions[token]["gate_status"] = new_gate
            _sessions[token]["last_activity"] = datetime.utcnow()
            for key, value in updates.items():
                if key in _sessions[token]:
                    _sessions[token][key] = value

    def get_gate_status(self, token: str) -> GateStatus:
        """Get current gate status without validation."""
        if token not in _sessions:
            return GateStatus.INIT
        return _sessions[token].get("gate_status", GateStatus.INIT)

    def _log_incident(self, token: str, incident_type: str,
                      attempted_gate, current_gate=None):
        """Log HITL security incidents."""
        short_token = (token[:8] + "...") if token and len(token) > 8 else str(token)
        print(
            f"[SECURITY INCIDENT] {datetime.utcnow().isoformat()} | "
            f"Token: {short_token} | Type: {incident_type} | "
            f"Attempted: {attempted_gate} | Current: {current_gate}"
        )
        # V2: write to incident log in Cloudinary/DB


# Singleton instance
hitl = HITLValidator()
