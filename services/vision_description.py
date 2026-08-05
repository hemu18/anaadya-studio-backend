"""
Anaadya Studio - Vision Description Service
Uses GPT-4o/4o-mini Vision to describe jewellery precisely.
"""
import base64
from openai import AsyncOpenAI
from config.settings import settings

VISION_PROMPT = """You are a luxury jewellery fashion photographer's assistant.

Look at this jewellery photo carefully and describe it in precise detail
for use in a professional fashion photography prompt.

Return ONLY a single paragraph covering:
- Jewellery type
- Metal colour and finish
- Shape and structure
- Key design motifs
- Stone or pearl details
- Approximate size
- Overall style

Write only the description. No labels, no bullet points."""


class VisionDescriptionService:

    def __init__(self):
        self._client = None

    @property
    def client(self):
        if self._client is None:
            self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        return self._client

    async def describe_jewellery(self, image_bytes: bytes, content_type: str = "image/jpeg") -> str:
        b64_image = base64.b64encode(image_bytes).decode("utf-8")
        if "png" in content_type:
            media_type = "image/png"
        elif "webp" in content_type:
            media_type = "image/webp"
        else:
            media_type = "image/jpeg"

        for model in ["gpt-4o", "gpt-4o-mini"]:
            try:
                response = await self.client.chat.completions.create(
                    model=model,
                    messages=[{
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:{media_type};base64,{b64_image}",
                                    "detail": "high",
                                },
                            },
                            {"type": "text", "text": VISION_PROMPT},
                        ],
                    }],
                    max_tokens=250,
                    temperature=0.3,
                )
                description = response.choices[0].message.content.strip()
                print(f"[Vision] Described using {model}: {description[:80]}...")
                return description
            except Exception as e:
                print(f"[Vision] {model} failed: {e}")
                continue

        return "Traditional gold jewellery with intricate detailing"


vision_service = VisionDescriptionService()
