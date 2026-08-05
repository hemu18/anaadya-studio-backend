"""
Anaadya Studio - Model Image Pipeline
Generates model without jewellery then composites exact piece
"""
import asyncio
from config.rotation_matrix import SLOT_MAP
from services.openai_service import openai_service
from services.compositing_engine import compositing_engine


def build_model_prompt(product_type, complexion, outfit, hairstyle, occasion):
    pt = product_type.lower()
    if pt in ("earrings", "jhumka", "jhumkas", "ear stud", "ear studs", "chandbali"):
        jewellery_instruction = (
            f"CRITICAL: The model must have completely BARE EARS with NO earrings. "
            f"Both ear lobes must be clearly visible. "
            f"Hairstyle {hairstyle} must be styled AWAY from the ears — ears fully exposed."
        )
    elif pt in ("necklace", "choker", "pendant"):
        jewellery_instruction = "CRITICAL: The model must have a completely BARE NECK with NO necklace. Neck and upper chest clearly visible."
    elif pt in ("maangtika", "maang tikka", "tikka"):
        jewellery_instruction = "CRITICAL: The model's forehead must be completely BARE with NO maangtika. Forehead and centre parting clearly visible."
    else:
        jewellery_instruction = "CRITICAL: The model must have NO jewellery of any kind. All jewellery areas bare and clearly visible."

    return (
        f"Professional fashion photography portrait of a young South Asian woman.\n\n"
        f"{jewellery_instruction}\n\n"
        f"MODEL: Age 22-32, Indian features, Complexion: {complexion}, "
        f"Outfit: {outfit} for {occasion}, Hairstyle: {hairstyle}, "
        f"Expression: warm joyful smile, radiant, happy, glowing — as if she is celebrating wearing her finest jewellery. FICTIONAL AI-generated model only.\n\n"
        f"COMPOSITION: Portrait, shallow depth of field, minimal festive luxury background, "
        f"professional fashion photography. Face and neck/ear area in sharp focus.\n\n"
        f"ABSOLUTE REQUIREMENT: The model must have ZERO earrings. Completely bare ear lobes with NO jewellery whatsoever. If earrings appear in the output, it is wrong. Bare skin ear lobes only."
    )


class ModelPipeline:

    async def generate(self, jewellery_bytes: bytes, product_type: str, rotation_slot: str, occasion: str = "Festive", content_type: str = "image/jpeg", width_cm: float = None, height_cm: float = None) -> list:
        slot = SLOT_MAP.get(rotation_slot, SLOT_MAP.get("A"))
        model_prompt = build_model_prompt(product_type, slot["complexion"], slot["outfit"], slot["hairstyle"], occasion)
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
