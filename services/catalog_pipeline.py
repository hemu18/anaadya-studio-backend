"""
Anaadya Studio - Catalog Image Pipeline
Generates scene + composites exact jewellery
"""
import asyncio
from services.openai_service import openai_service
from services.compositing_engine import compositing_engine

SCENE_PROMPT = (
    "Create a beautiful luxury jewellery catalogue background scene. "
    "IMPORTANT: The scene must have NO jewellery in it. "
    "The centre area must be completely empty and clear. "
    "SURFACE: Ivory silk fabric or white marble. Clean and smooth. "
    "PROPS arranged only at edges and corners: "
    "natural jasmine flowers, small brass diya (unlit), rose petals. "
    "LIGHTING: Soft diffused warm natural light from top-left. "
    "The centre 40% of the image must be completely clear clean surface with NO stand, NO holder, NO display prop in the centre. "
    "Warm ivory and gold tones. No text, no watermarks, no jewellery."
)


class CatalogPipeline:

    async def generate(self, jewellery_bytes: bytes, product_type: str, content_type: str = "image/jpeg", width_cm: float = None, height_cm: float = None) -> list:
        scene_tasks = [
            openai_service._generate_single(SCENE_PROMPT, "1024x1024"),
            openai_service._generate_single(SCENE_PROMPT, "1024x1024"),
        ]
        scene_results = await asyncio.gather(*scene_tasks, return_exceptions=True)
        variations = []
        for i, scene_result in enumerate(scene_results):
            if isinstance(scene_result, Exception):
                print(f"[CatalogPipeline] Scene {i+1} failed: {scene_result}")
                continue
            try:
                composited = compositing_engine.composite_catalog(
                    jewellery_bytes=jewellery_bytes,
                    scene_bytes=scene_result,
                    product_type=product_type,
                    width_cm=width_cm,
                    height_cm=height_cm,
                )
                variations.append({"variation_index": i + 1, "image_bytes": composited})
            except Exception as e:
                print(f"[CatalogPipeline] Composite {i+1} failed: {e}")
        if not variations:
            raise Exception("Catalog image generation failed.")
        return variations


catalog_pipeline = CatalogPipeline()
