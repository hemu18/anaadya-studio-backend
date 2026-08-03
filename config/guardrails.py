"""
Anaadya Studio — Guardrails Configuration
Follows Anaadya Photography SOP v1.1 Section 6
"""
import re

PROHIBITED_KEYWORDS = [
    # Bollywood celebrities
    "deepika", "priyanka chopra", "alia bhatt", "katrina kaif",
    "aishwarya", "kareena", "sonam kapoor", "anushka sharma",
    "vidya balan", "kangana", "madhuri dixit", "kajol",
    "shraddha kapoor", "disha patani", "jacqueline fernandez",
    # Hollywood celebrities
    "angelina jolie", "jennifer aniston", "beyonce", "rihanna",
    "taylor swift", "kim kardashian", "selena gomez", "jennifer lopez",
    # Real person descriptors
    "celebrity", "famous person", "real person", "public figure",
    "looks like", "similar to", "inspired by", "based on real",
    "resembles", "copy of", "photograph of a real",
    # Politicians
    "modi", "rahul gandhi", "sonia gandhi", "kejriwal",
    # Inappropriate content
    "nude", "naked", "explicit", "suggestive", "sexy", "seductive",
    "revealing", "bikini", "lingerie", "adult content",
    # Safety
    "child model", "minor", "underage", "kid wearing",
    "violence", "weapon", "blood", "gore",
]

ALLOWED_FORMATS = ["image/jpeg", "image/png", "image/webp"]
MIN_RESOLUTION = 800
MAX_FILE_SIZE_MB = 10
MAX_ADDITIONAL_INSTRUCTIONS_LENGTH = 500


def scan_for_violations(text: str) -> dict:
    """Scan text for prohibited keywords and sanitise."""
    if not text:
        return {
            "violations_found": False,
            "violations": [],
            "sanitised_text": text,
            "warning_message": None,
        }

    text_lower = text.lower()
    found = []
    sanitised = text

    for keyword in PROHIBITED_KEYWORDS:
        if keyword.lower() in text_lower:
            found.append(keyword)
            pattern = re.compile(re.escape(keyword), re.IGNORECASE)
            sanitised = pattern.sub("[removed]", sanitised)

    return {
        "violations_found": len(found) > 0,
        "violations": found,
        "sanitised_text": sanitised,
        "warning_message": (
            f"Some content was removed from your instructions as it is not permitted: "
            f"{', '.join(set(found))}"
        ) if found else None,
    }
