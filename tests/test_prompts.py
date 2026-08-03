"""
Test Suite — Prompt Builder
"""
import pytest
from config.prompts import build_prompt


def test_catalog_prompt_builds():
    prompt = build_prompt(
        image_type="catalog",
        product_type="Earrings",
        product_name="Peacock Jhumka",
    )
    assert "Earrings" in prompt
    assert len(prompt) > 100
    assert len(prompt) <= 4000


def test_model_prompt_builds():
    prompt = build_prompt(
        image_type="model",
        product_type="Earrings",
        product_name="Peacock Jhumka",
        width_cm=2.0,
        length_cm=5.0,
        complexion="Wheatish",
        outfit="Organza Saree",
        hairstyle="Half-up",
        occasion="Festive",
    )
    assert "Wheatish" in prompt
    assert "Organza Saree" in prompt
    assert "Half-up" in prompt
    assert "Festive" in prompt
    assert "2.0" in prompt
    assert "5.0" in prompt


def test_dimension_prompt_builds():
    prompt = build_prompt(
        image_type="dimension",
        product_type="Earrings",
        product_name="Peacock Jhumka",
        width_cm=2.0,
        length_cm=5.0,
    )
    assert "2.0" in prompt
    assert "5.0" in prompt
    assert "dimension" in prompt.lower() or "measurement" in prompt.lower()


def test_unknown_type_raises():
    with pytest.raises(ValueError):
        build_prompt(
            image_type="unknown",
            product_type="Earrings",
            product_name="Test",
        )


def test_prompt_capped_at_4000():
    long_instructions = "A" * 1000
    prompt = build_prompt(
        image_type="catalog",
        product_type="Earrings",
        product_name="Test",
        additional_instructions=long_instructions,
    )
    assert len(prompt) <= 4000


def test_negative_prompt_included():
    prompt = build_prompt(
        image_type="catalog",
        product_type="Earrings",
        product_name="Test",
    )
    assert "DO NOT" in prompt


def test_additional_instructions_appended():
    prompt = build_prompt(
        image_type="catalog",
        product_type="Earrings",
        product_name="Test",
        additional_instructions="Focus on the stone detail",
    )
    assert "Focus on the stone detail" in prompt


def test_empty_additional_instructions_ignored():
    prompt1 = build_prompt("catalog", "Earrings", "Test")
    prompt2 = build_prompt("catalog", "Earrings", "Test", additional_instructions="")
    assert prompt1 == prompt2
