"""
Anaadya Studio - Model Pipeline V3
Composite with constrained hairstyles for reliable ear placement.
"""
import asyncio
from config.rotation_matrix import SLOT_MAP
from services.openai_service import openai_service
from services.compositing_engine import compositing_engine


def build_model_prompt(product_type, complexion, outfit, hairstyle, occasion):
    pt = product_type.lower()
    if pt in ("earrings", "jhumka", "jhumkas", "ear stud", "ear studs", "chandbali"):
        jewellery_note = (
            f"EARS: Both ear lobes completely bare — zero earrings, zero piercings. "
            f"Hairstyle '{hairstyle}' keeps both ears fully exposed with zero hair covering them."
        )
    elif pt in ("necklace", "choker", "pendant"):
        jewellery_note = "NECK: Completely bare — zero necklace. Clean bare skin on neck and chest."
    elif pt in ("maangtika", "maang tikka", "tikka"):
        jewellery_note = "FOREHEAD: Completely bare — zero maangtika. Centre parting fully visible."
    else:
        jewellery_note = "JEWELLERY: Model must wear ZERO jewellery of any kind."

    return (
        f"Professional fashion photography portrait of a young South Asian woman.\n\n"
        f"CRITICAL — NO JEWELLERY:\n{jewellery_note}\n"
        f"Absolutely ZERO jewellery on the model. Any jewellery in output is wrong.\n\n"
        f"MODEL:\n"
        f"- Age 22-32, South Asian, Indian features, Complexion: {complexion}\n"
        f"- Outfit: {outfit} for {occasion}\n"
        f"- Hairstyle: {hairstyle}\n"
        f"- Expression: warm radiant smile, joyful and glowing\n"
        f"- FICTIONAL AI model only\n\n"
        f"COMPOSITION: Portrait, shallow depth of field, warm festive bokeh, "
        f"professional fashion photography. No text. No watermarks."
    )[:4000]


class ModelPipeline:

    async def generate(self, jewellery_bytes, product_type, rotation_slot, occasion="Festive", content_type="image/jpeg", width_cm=None, height_cm=None):
        slot = SLOT_MAP.get(rotation_slot, SLOT_MAP.get("A"))

        model_prompt = build_model_prompt(
            product_type=product_type,
            complexion=slot["complexion"],
            outfit=slot["outfit"],
            hairstyle=slot["hairstyle"],
            occasion=occasion,
        )

        model_tasks = [
            openai_service._generate_single(model_prompt, "1024x1536"),
            openai_service._generate_single(model_prompt, "1024x1536"),
        ]
        model_results = await asyncio.gather(*model_tasks, return_exceptions=True)

        variations = []
        for i, model_result in enumerate(model_results):
            if isinstance(model_result, Exception):
                print(f"[ModelPipeline] Model {i+1} failed: {model_result}")
                continue
            try:
                composited = compositing_engine.composite_model(
                    jewellery_bytes=jewellery_bytes,
                    model_bytes=model_result,
                    product_type=product_type,
                    width_cm=width_cm,
                    height_cm=height_cm,
                )
                variations.append({"variation_index": i + 1, "image_bytes": composited})
            except Exception as e:
                print(f"[ModelPipeline] Composite {i+1} failed: {e}")
                variations.append({"variation_index": i + 1, "image_bytes": model_result})

        if not variations:
            raise Exception("Model image generation failed.")
        return variations


model_pipeline = ModelPipeline()
