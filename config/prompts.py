"""
Anaadya Studio — Prompt Templates
All prompts follow the Anaadya Photography SOP v1.1
"""

PROMPTS = {
    "catalog": {
        "base": (
            "Act as a professional fashion photographer specialising in luxury jewellery catalogues. "
            "Create a beautiful, professional catalogue image of the {product_type} shown in the reference image.\n\n"
            "JEWELLERY RULES — CRITICAL:\n"
            "- Keep the {product_type} EXACTLY as shown in the reference — no modifications to design, colour, stones, or metal finish\n"
            "- The jewellery must be the SOLE focal point\n\n"
            "SURFACE:\n"
            "- Place on an elegant brass stand or carved wooden display that complements without clashing\n"
            "- Alternatively: lay flat on ivory silk or white marble surface\n\n"
            "BACKGROUND:\n"
            "- Clean ivory silk OR white marble — no patterns, no distractions\n"
            "- Soft warm gradient — never stark white or dark\n\n"
            "PROPS — choose 2-3 maximum:\n"
            "- Natural jasmine flowers (loose)\n"
            "- Small brass diya (unlit)\n"
            "- Fresh rose petals scattered gently\n"
            "- Carved wooden or brass box (closed)\n"
            "- Raw silk fabric fold (one edge visible)\n\n"
            "LIGHTING:\n"
            "- Soft diffused natural light from top-left\n"
            "- Gentle reflections on surface\n"
            "- Soft natural shadows — not eliminated entirely\n"
            "- No harsh flash or artificial light\n\n"
            "OUTPUT:\n"
            "- Professional luxury jewellery catalogue quality\n"
            "- No text, watermarks, logos, or branding visible\n"
            "- Photorealistic — not illustrated"
        ),
        "negative": (
            "\n\nDO NOT include: harsh lighting, flash photography, busy patterns, "
            "modern props, plastic items, multiple competing focal points, text overlays, "
            "watermarks, logos, or any modification to the jewellery design whatsoever."
        ),
    },

    "model": {
        "base": (
            "Act as a professional fashion photographer specialising in luxury jewellery. "
            "Create a beautiful portrait photograph of a young woman wearing the {product_type} "
            "shown in the reference image.\n\n"
            "JEWELLERY RULES — CRITICAL:\n"
            "- The {product_type} must appear EXACTLY as shown in the reference — no design changes\n"
            "- Correct visual scale: {width_cm} cm wide × {length_cm} cm long — must look naturally wearable\n"
            "- The jewellery is the PRIMARY focal point\n\n"
            "MODEL:\n"
            "- Young South Asian woman, Indian features, age 22-32\n"
            "- Complexion: {complexion}\n"
            "- Outfit: {outfit} — authentic, beautifully draped, appropriate for {occasion}\n"
            "- Hairstyle: {hairstyle} — neat, styled, complementing the jewellery\n"
            "- Expression: calm, confident, gracefully elegant — not overdramatic or stiff\n"
            "- IMPORTANT: This must be a FICTIONAL AI-generated model — must NOT resemble any real person\n\n"
            "OCCASION: {occasion}\n\n"
            "COMPOSITION:\n"
            "- Portrait orientation, shallow depth of field, jewellery in sharp focus\n"
            "- Background: minimal festive luxury — soft bokeh, warm architectural detail\n"
            "- Background must never compete with the jewellery\n"
            "- Fresh, unique composition\n\n"
            "LIGHTING:\n"
            "- Warm natural light with soft fill\n"
            "- Professional fashion photography standard\n\n"
            "OUTPUT:\n"
            "- Photorealistic professional fashion photography\n"
            "- No text, watermarks, or branding visible\n"
            "- Suitable for luxury jewellery brand website and Instagram"
        ),
        "negative": (
            "\n\nDO NOT include: revealing or inappropriate clothing, suggestive poses, "
            "text overlays, busy backgrounds, skin lightening, unrealistic body proportions, "
            "celebrity or real person resemblance, any modification to the jewellery design."
        ),
    },

    "dimension": {
        "base": (
            "Create a clean, professional jewellery dimension diagram for a product catalogue.\n\n"
            "PRODUCT:\n"
            "- Show the {product_type} from the reference image clearly and completely\n"
            "- Product must be the ONLY element — no model, no props, no decoration\n"
            "- Pure white or very light grey background\n"
            "- Jewellery centred with generous white space on all sides\n\n"
            "DIMENSIONS:\n"
            "- Display: {width_cm} cm (W) × {length_cm} cm (L)\n"
            "- Add clean dimension lines beside the product\n"
            "- Labels in minimal sans-serif font, dark grey colour\n"
            "- Standard technical illustration measurement style\n\n"
            "STYLE:\n"
            "- Technical product catalogue illustration\n"
            "- Clean, minimal, no decorative elements\n"
            "- Professional measurement diagram\n"
            "- High contrast — jewellery must be clearly visible\n\n"
            "OUTPUT:\n"
            "- Square format\n"
            "- No text other than dimension labels\n"
            "- No watermarks or branding"
        ),
        "negative": (
            "\n\nDO NOT include: models, props, backgrounds, patterns, decorative elements, "
            "additional text beyond dimensions, watermarks, logos, or any modification to the jewellery."
        ),
    },
}


def build_prompt(
    image_type: str,
    product_type: str,
    product_name: str,
    width_cm: float = None,
    length_cm: float = None,
    complexion: str = None,
    outfit: str = None,
    hairstyle: str = None,
    occasion: str = None,
    additional_instructions: str = None,
) -> str:
    template = PROMPTS.get(image_type)
    if not template:
        raise ValueError(f"Unknown image type: {image_type}")

    prompt = template["base"].format(
        product_type=product_type,
        product_name=product_name,
        width_cm=width_cm or "N/A",
        length_cm=length_cm or "N/A",
        complexion=complexion or "Medium",
        outfit=outfit or "Traditional Indian attire",
        hairstyle=hairstyle or "Elegant updo",
        occasion=occasion or "Festive",
    )

    prompt += template["negative"]

    if additional_instructions and additional_instructions.strip():
        prompt += f"\n\nAdditional instructions: {additional_instructions.strip()}"

    # Cap at 4000 chars
    if len(prompt) > 4000:
        prompt = prompt[:3990] + "..."

    return prompt
