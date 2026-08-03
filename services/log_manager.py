"""
Anaadya Studio — Generation Log Manager
Manages the generation log stored as JSON.
V1: in-memory with periodic Cloudinary sync.
V2: PostgreSQL.
"""
import uuid
import csv
import io
import json
import os
from datetime import datetime
from typing import Optional


LOG_FILE = "/tmp/anaadya_generation_log.json"


class LogManager:

    def __init__(self):
        self._entries = []
        self._load_from_file()

    def _load_from_file(self):
        """Load log from local temp file if exists."""
        try:
            if os.path.exists(LOG_FILE):
                with open(LOG_FILE, "r") as f:
                    data = json.load(f)
                    self._entries = data.get("entries", [])
        except Exception as e:
            print(f"[LogManager] Could not load log file: {e}")
            self._entries = []

    def _save_to_file(self):
        """Persist log to local temp file."""
        try:
            with open(LOG_FILE, "w") as f:
                json.dump({"entries": self._entries}, f, indent=2)
        except Exception as e:
            print(f"[LogManager] Could not save log file: {e}")

    def create_entry(
        self,
        session_token: str,
        product_name: str,
        product_type: str,
        image_type: str,
        rotation_slot: Optional[str] = None,
        complexion: Optional[str] = None,
        outfit: Optional[str] = None,
        hairstyle: Optional[str] = None,
        occasion: Optional[str] = None,
        width_cm: Optional[float] = None,
        length_cm: Optional[float] = None,
    ) -> str:
        """Create a new log entry and return the log_id."""
        log_id = str(uuid.uuid4())

        entry = {
            "log_id": log_id,
            "session_token": (session_token[:8] + "...") if session_token else "N/A",
            "product_name": product_name,
            "product_type": product_type,
            "image_type": image_type,
            "date": datetime.utcnow().isoformat() + "Z",
            "rotation_slot": rotation_slot,
            "complexion": complexion,
            "outfit": outfit,
            "hairstyle": hairstyle,
            "occasion": occasion,
            "dimensions": {
                "width_cm": width_cm,
                "length_cm": length_cm,
            } if width_cm or length_cm else None,
            "tool_used": "dall-e-3",
            "attempts": 1,
            "approval_status": "pending",
            "cloudinary_url": None,
            "download_confirmed": False,
            "user_note": None,
        }

        self._entries.append(entry)
        self._save_to_file()
        return log_id

    def update_entry(self, log_id: str, **updates):
        """Update fields on an existing log entry."""
        for entry in self._entries:
            if entry["log_id"] == log_id:
                entry.update(updates)
                break
        self._save_to_file()

    def increment_attempts(self, log_id: str):
        """Increment the attempts counter on a log entry."""
        for entry in self._entries:
            if entry["log_id"] == log_id:
                entry["attempts"] = entry.get("attempts", 1) + 1
                break
        self._save_to_file()

    def get_entries(
        self,
        image_type: Optional[str] = None,
        status: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> dict:
        """Get filtered, paginated log entries."""
        entries = list(self._entries)

        # Apply filters
        if image_type:
            entries = [e for e in entries if e.get("image_type") == image_type]
        if status:
            entries = [e for e in entries if e.get("approval_status") == status]
        if date_from:
            entries = [e for e in entries if e.get("date", "") >= date_from]
        if date_to:
            entries = [e for e in entries if e.get("date", "") <= date_to + "Z"]

        # Sort newest first
        entries.sort(key=lambda x: x.get("date", ""), reverse=True)

        total = len(entries)
        paginated = entries[offset: offset + limit]

        return {"total": total, "entries": paginated}

    def export_csv(
        self,
        image_type: Optional[str] = None,
        status: Optional[str] = None,
    ) -> bytes:
        """Export filtered log entries as CSV bytes."""
        result = self.get_entries(
            image_type=image_type,
            status=status,
            limit=10000,
        )
        entries = result["entries"]

        if not entries:
            return b"No entries found"

        output = io.StringIO()

        # Flatten nested fields for CSV
        flat_entries = []
        for e in entries:
            flat = {
                "log_id": e.get("log_id", ""),
                "product_name": e.get("product_name", ""),
                "product_type": e.get("product_type", ""),
                "image_type": e.get("image_type", ""),
                "date": e.get("date", ""),
                "rotation_slot": e.get("rotation_slot", ""),
                "complexion": e.get("complexion", ""),
                "outfit": e.get("outfit", ""),
                "hairstyle": e.get("hairstyle", ""),
                "occasion": e.get("occasion", ""),
                "width_cm": (e.get("dimensions") or {}).get("width_cm", ""),
                "length_cm": (e.get("dimensions") or {}).get("length_cm", ""),
                "tool_used": e.get("tool_used", ""),
                "attempts": e.get("attempts", ""),
                "approval_status": e.get("approval_status", ""),
                "download_confirmed": e.get("download_confirmed", ""),
                "user_note": e.get("user_note", ""),
            }
            flat_entries.append(flat)

        writer = csv.DictWriter(output, fieldnames=flat_entries[0].keys())
        writer.writeheader()
        writer.writerows(flat_entries)

        return output.getvalue().encode("utf-8")


# Singleton instance
log_manager = LogManager()
