"""
Anaadya Studio — OpenAI DALL-E 3 Service
Handles image generation with retry logic
"""
import asyncio
import httpx
from openai import AsyncOpenAI
from config.settings import settings

IMAGE_SIZES = {
    "catalog": "1024x1024",
    "dimension": "1024x1024",
    "model": "1024x1792",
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
        """
        Generate 2 variations in parallel.
        Returns list of dicts with variation_index and image_url.
        """
        size = IMAGE_SIZES.get(image_type, "1024x1024")

        tasks = [
            self._generate_single(prompt, size),
            self._generate_single(prompt, size),
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        variations = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"[OpenAI] Variation {i+1} failed: {result}")
                continue
            variations.append({
                "variation_index": i + 1,
                "image_url": result,
            })

        if not variations:
            raise Exception("Image generation failed on all attempts. Please try again.")

        return variations

    async def _generate_single(self, prompt: str, size: str) -> str:
        """Generate a single image with one retry on failure."""
        for attempt in range(2):
            try:
                response = await self.client.images.generate(
                    model="dall-e-3",
                    prompt=prompt,
                    size=size,
                    quality="hd",
                    style="natural",
                    n=1,
                )
                return response.data[0].url

            except Exception as e:
                error_str = str(e).lower()

                # Rate limit — wait and retry
                if "rate_limit" in error_str or "429" in error_str:
                    if attempt == 0:
                        print("[OpenAI] Rate limit hit — waiting 10s before retry")
                        await asyncio.sleep(10)
                        continue

                # Content policy violation — don't retry
                if "content_policy" in error_str or "safety" in error_str:
                    raise Exception(
                        "CONTENT_POLICY: This image could not be generated. "
                        "Please adjust the product description and try again."
                    )

                # Other error — retry once
                if attempt == 0:
                    print(f"[OpenAI] Error on attempt 1: {e} — retrying")
                    await asyncio.sleep(3)
                    continue

                raise e

        raise Exception("Generation failed after retries.")

    async def download_image(self, image_url: str) -> bytes:
        """
        Download image bytes from OpenAI temporary URL.
        Must be called immediately — URL expires in ~60 minutes.
        """
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(image_url)
            response.raise_for_status()
            return response.content


# Singleton instance
openai_service = OpenAIService()
