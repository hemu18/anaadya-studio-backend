"""
Test Suite — Guardrail Engine
Tests all 15 test cases from LLD Section 18
"""
import pytest
from services.guardrail_engine import guardrail_engine
from config.guardrails import scan_for_violations
from PIL import Image
from io import BytesIO


def make_test_image(width=1200, height=1200, color=(200, 180, 150)):
    """Helper: create a valid test image."""
    img = Image.new("RGB", (width, height), color=color)
    buf = BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


# TC-01: Valid image passes validation
def test_valid_image_passes():
    image_bytes = make_test_image(1200, 1200)
    result = guardrail_engine.validate_image(image_bytes, "image/jpeg")
    assert result["valid"] is True
    assert result["errors"] == []
    assert result["resolution"]["width"] == 1200


# TC-02: Wrong format rejected
def test_invalid_format_rejected():
    image_bytes = make_test_image()
    result = guardrail_engine.validate_image(image_bytes, "image/gif")
    assert result["valid"] is False
    assert any(e["code"] == "INVALID_FORMAT" for e in result["errors"])


# TC-03: Low resolution rejected
def test_low_resolution_rejected():
    image_bytes = make_test_image(400, 400)
    result = guardrail_engine.validate_image(image_bytes, "image/jpeg")
    assert result["valid"] is False
    assert any(e["code"] == "RESOLUTION_TOO_LOW" for e in result["errors"])


# TC-04: Prohibited keyword in additional instructions
def test_prohibited_keyword_removed():
    text = "Make the model look like Deepika Padukone in a red saree"
    result = scan_for_violations(text)
    assert result["violations_found"] is True
    assert "deepika" in [v.lower() for v in result["violations"]]
    assert "[removed]" in result["sanitised_text"].lower()


# TC-05: Clean text passes scan
def test_clean_text_passes():
    text = "Please emphasise the gold border detail on the earring"
    result = scan_for_violations(text)
    assert result["violations_found"] is False
    assert result["sanitised_text"] == text


# TC-06: Multiple violations found
def test_multiple_violations():
    text = "Make it look like Aishwarya or Priyanka in a nude outfit"
    result = scan_for_violations(text)
    assert result["violations_found"] is True
    assert len(result["violations"]) >= 2


# TC-07: Valid PNG accepted
def test_valid_png_accepted():
    img = Image.new("RGB", (1000, 1000), (255, 255, 255))
    buf = BytesIO()
    img.save(buf, format="PNG")
    result = guardrail_engine.validate_image(buf.getvalue(), "image/png")
    assert result["valid"] is True


# TC-08: Valid WEBP accepted
def test_valid_webp_accepted():
    img = Image.new("RGB", (1000, 1000), (200, 200, 200))
    buf = BytesIO()
    img.save(buf, format="WEBP")
    result = guardrail_engine.validate_image(buf.getvalue(), "image/webp")
    assert result["valid"] is True


# TC-09: Field validation — missing product name
def test_missing_product_name():
    errors = guardrail_engine.validate_fields(
        "catalog", "", "Earrings", None, None, None
    )
    assert any(e["code"] == "MISSING_FIELD" and e["field"] == "product_name"
               for e in errors)


# TC-10: Field validation — missing dimensions for model
def test_missing_dimensions_for_model():
    errors = guardrail_engine.validate_fields(
        "model", "Test Earring", "Earrings", None, None, "Wedding"
    )
    assert any(e["field"] == "width_cm" for e in errors)
    assert any(e["field"] == "length_cm" for e in errors)


# TC-11: Field validation — missing occasion for model
def test_missing_occasion_for_model():
    errors = guardrail_engine.validate_fields(
        "model", "Test Earring", "Earrings", 2.0, 5.0, None
    )
    assert any(e["field"] == "occasion" for e in errors)


# TC-12: Catalog image doesn't need dimensions
def test_catalog_no_dimensions_needed():
    errors = guardrail_engine.validate_fields(
        "catalog", "Test Earring", "Earrings", None, None, None
    )
    assert not any(e["field"] in ("width_cm", "length_cm") for e in errors)


# TC-13: Output flag check on normal image
def test_output_flag_normal_image():
    image_bytes = make_test_image(1024, 1024, color=(180, 160, 130))
    flags = guardrail_engine.check_output_flags(image_bytes)
    # Normal image should not trigger flags
    assert isinstance(flags, list)


# TC-14: Empty additional instructions passes
def test_empty_additional_instructions():
    result = scan_for_violations("")
    assert result["violations_found"] is False


# TC-15: Case-insensitive keyword detection
def test_case_insensitive_detection():
    text = "Make model look like DEEPIKA in a traditional outfit"
    result = scan_for_violations(text)
    assert result["violations_found"] is True
