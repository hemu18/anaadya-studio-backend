"""
Anaadya Studio — Guardrail Engine
Input and output validation per SOP v1.1 Section 6
"""
from PIL import Image
from io import BytesIO
from config.guardrails import (
    scan_for_violations,
    ALLOWED_FORMATS,
    MIN_RESOLUTION,
    MAX_FILE_SIZE_MB,
)


class GuardrailEngine:

    def validate_image(self, image_bytes: bytes, content_type: str) -> dict:
        """
        Full input validation for uploaded jewellery image.
        Returns dict with valid flag, errors list, and resolution.
        """
        errors = []
        resolution = None

        # Format check
        if content_type not in ALLOWED_FORMATS:
            errors.append({
                "field": "image",
                "code": "INVALID_FORMAT",
                "user_message": "Please upload a JPG, PNG, or WEBP image",
            })
            return {"valid": False, "errors": errors, "resolution": None}

        # File size check
        size_mb = len(image_bytes) / (1024 * 1024)
        if size_mb > MAX_FILE_SIZE_MB:
            errors.append({
                "field": "image",
                "code": "FILE_TOO_LARGE",
                "user_message": f"Image must be under {MAX_FILE_SIZE_MB}MB",
            })

        # Resolution check
        try:
            img = Image.open(BytesIO(image_bytes))
            width, height = img.size
            resolution = {"width": width, "height": height}

            if width < MIN_RESOLUTION or height < MIN_RESOLUTION:
                errors.append({
                    "field": "image",
                    "code": "RESOLUTION_TOO_LOW",
                    "user_message": (
                        f"Image must be at least {MIN_RESOLUTION}×{MIN_RESOLUTION} "
                        f"pixels for best quality. Your image is {width}×{height}px."
                    ),
                })
        except Exception as e:
            errors.append({
                "field": "image",
                "code": "IMAGE_CORRUPT",
                "user_message": "Image could not be read. Please try a different file.",
            })

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "resolution": resolution,
        }

    def validate_fields(self, image_type: str, product_name: str,
                        product_type: str, width_cm, length_cm,
                        occasion: str) -> list:
        """Validate required product detail fields."""
        errors = []

        if not product_name or not product_name.strip():
            errors.append({
                "field": "product_name",
                "code": "MISSING_FIELD",
                "user_message": "Please enter the product name",
            })

        if not product_type:
            errors.append({
                "field": "product_type",
                "code": "MISSING_FIELD",
                "user_message": "Please select the product type",
            })

        if image_type in ("model", "dimension"):
            if not width_cm:
                errors.append({
                    "field": "width_cm",
                    "code": "MISSING_FIELD",
                    "user_message": "Please enter the width in cm",
                })
            if not length_cm:
                errors.append({
                    "field": "length_cm",
                    "code": "MISSING_FIELD",
                    "user_message": "Please enter the length in cm",
                })

        if image_type == "model" and not occasion:
            errors.append({
                "field": "occasion",
                "code": "MISSING_FIELD",
                "user_message": "Please select the occasion",
            })

        return errors

    def scan_prompt(self, text: str) -> dict:
        """Scan user-provided additional instructions for violations."""
        return scan_for_violations(text)

    def check_output_flags(self, image_bytes: bytes) -> list:
        """
        Heuristic checks on generated image output.
        Returns list of flag objects. Human checklist is the primary guardrail.
        """
        flags = []

        try:
            img = Image.open(BytesIO(image_bytes)).convert("RGB")
            width, height = img.size

            # Check corners for high-contrast areas (potential text/watermark)
            corner_size_w = max(1, width // 5)
            corner_size_h = max(1, height // 10)

            corner_regions = [
                img.crop((0, 0, corner_size_w, corner_size_h)),
                img.crop((width - corner_size_w, 0, width, corner_size_h)),
                img.crop((0, height - corner_size_h, corner_size_w, height)),
                img.crop((width - corner_size_w, height - corner_size_h, width, height)),
            ]

            for region in corner_regions:
                pixels = list(region.getdata())
                if not pixels:
                    continue
                brightness = [sum(p) / 3 for p in pixels]
                contrast = max(brightness) - min(brightness)
                if contrast > 210:
                    flags.append({
                        "flag_id": "TEXT_POSSIBLE",
                        "severity": "warning",
                        "message": (
                            "Text or overlay may be visible in a corner of the image. "
                            "Please verify before approving."
                        ),
                    })
                    break  # Flag once only

            # Check if image is very dark (possible generation failure)
            all_pixels = list(img.getdata())
            avg_brightness = sum(sum(p) / 3 for p in all_pixels) / len(all_pixels)
            if avg_brightness < 15:
                flags.append({
                    "flag_id": "IMAGE_TOO_DARK",
                    "severity": "warning",
                    "message": "Image appears very dark. Generation may not have worked correctly.",
                })

        except Exception:
            pass  # Don't block generation on flag check failure

        return flags


# Singleton instance
guardrail_engine = GuardrailEngine()
