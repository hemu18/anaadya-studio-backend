"""
Anaadya Studio - Model Image Pipeline V2
Uses GPT-4o Vision description for natural jewellery placement.
No compositing. Works for all hairstyles, all categories.
"""
import asyncio
from config.rotation_matrix import SLOT_MAP
from services.openai_service import openai_service
from services.vision_description import vision_service


def build_model_prompt(jewellery_description, product_type, complexion, outfit, hairstyle, occasion, width_cm=None, height_cm=None):
    pt = product_type.lower()

    if pt in ("earrings", "jhumka", "jhumkas", "ear stud", "ear studs", "chandbali"):
        size_note = f" Each earring approximately {width_cm}cm wide × {height_cm}cm long." if width_cm and height_cm else ""
        placement = (
            f"She is wearing these earrings on BOTH ears: {jewellery_description}.{size_note} "
            f"The earrings are clearly and prominently visible on both ear lobes. "
            f"Her hairstyle is {hairstyle} — styled so both ears are fully exposed and visible."
        )
    elif pt in ("necklace", "choker", "pendant"):
        placement = (
            f"She is wearing this necklace: {jewellery_description}. "
            f"The necklace is prominently visible on her neck and upper chest."
        )
    elif pt in ("maangtika", "maang tikka", "tikka"):
        placement = (
            f"She is wearing this maangtika: {jewellery_description}. "
            f"It is clearly visible on her forehead centre parting."
        )
    else:
        placement = f"She is wearing this jewellery: {jewellery_description}. It is prominently visible."

    return (
        f"Professional fashion photography portrait of a young South Asian woman "
        f"wearing luxury Indian jewellery.\n\n"
        f"JEWELLERY — MOST IMPORTANT:\n{placement}\n"
        f"Render the jewellery with photorealistic precision. "
        f"The jewellery is the primary focal point.\n\n"
        f"MODEL:\n"
        f"- Age 22-32, South Asian, Indian features\n"
        f"- Complexion: {complexion}\n"
        f"- Outfit: {outfit} for {occasion}\n"
        f"- Hairstyle: {hairstyle} — ears fully exposed\n"
        f"- Expression: warm radiant smile, joyful and glowing\n"
        f"- FICTIONAL AI model — not resembling any real person\n\n"
        f"COMPOSITION: Portrait, shallow depth of field, warm festive bokeh background, "
        f"professional fashion photography. No text. No watermarks."
    )[:4000]


class ModelPipeline:

    async def generate(self, jewellery_bytes, product_type, rotation_slot, occasion="Festive", content_type="image/jpeg", width_cm=None, height_cm=None):
        slot = SLOT_MAP.get(rotation_slot, SLOT_MAP.get("A"))

        # Step 1: Get exact jewellery description via Vision
        try:
            description = await vision_service.describe_jewellery(jewellery_bytes, content_type)
        except Exception as e:
            print(f"[ModelPipeline] Vision failed: {e}")
            description = f"Traditional {product_type} in gold with intricate detailing"

        # Step 2: Build prompt with exact description
        prompt = build_model_prompt(
            jewellery_description=description,
            product_type=product_type,
            complexion=slot["complexion"],
            outfit=slot["outfit"],
            hairstyle=slot["hairstyle"],
            occasion=occasion,
            width_cm=width_cm,
            height_cm=height_cm,
        )

        print(f"[ModelPipeline] Generating with description: {description[:80]}...")

        # Step 3: Generate 2 variations
        tasks = [
            openai_service._generate_single(prompt, "1024x1536"),
            openai_service._generate_single(prompt, "1024x1536"),
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        variations = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"[ModelPipeline] Variation {i+1} failed: {result}")
                continue
            variations.append({"variation_index": i + 1, "image_bytes": result})

        if not variations:
            raise Exception("Model image generation failed.")
        return variations


model_pipeline = ModelPipeline()
