"""
Anaadya Studio - OpenAI Image Generation Service
"""
import asyncio
import base64
from openai import AsyncOpenAI
from config.settings import settings

IMAGE_SIZES = {
    "catalog": "1024x1024",
    "dimension": "1024x1024",
    "model": "1024x1024",
}


class OpenAIService:

    def __init__(self):
        self._client = None

    @property
    def client(self):
        if self._client is None:
            self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        return self._client

    async def generate_variations(self, prompt: str, image_type: str) -> list:
        size = IMAGE_SIZES.get(image_type, "1024x1024")
        tasks = [self._generate_single(prompt, size), self._generate_single(prompt, size)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        variations = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"[OpenAI] Variation {i+1} failed: {result}")
                continue
            variations.append({"variation_index": i + 1, "image_bytes": result})
        if not variations:
            raise Exception("Image generation failed on all attempts.")
        return variations

    async def _generate_single(self, prompt: str, size: str) -> bytes:
        for attempt in range(2):
            try:
                response = await self.client.images.generate(
                    model="gpt-image-1",
                    prompt=prompt,
                    size=size,
                    n=1,
                )
                return base64.b64decode(response.data[0].b64_json)
            except Exception as e:
                if attempt == 0:
                    print(f"[OpenAI] Error attempt 1: {e} - retrying")
                    await asyncio.sleep(3)
                    continue
                raise e
        raise Exception("Generation failed.")

    async def download_image(self, image_url: str) -> bytes:
        import httpx
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(image_url)
            response.raise_for_status()
            return response.content


openai_service = OpenAIService()
