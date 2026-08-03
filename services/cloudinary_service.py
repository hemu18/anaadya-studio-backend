"""
Anaadya Studio — Cloudinary Service
Handles image storage, watermarking, and signed URL generation
"""
import time
import json
import httpx
import cloudinary
import cloudinary.uploader
import cloudinary.api
import cloudinary.utils
from config.settings import settings

# Configure Cloudinary
cloudinary.config(
    cloud_name=settings.CLOUDINARY_CLOUD_NAME,
    api_key=settings.CLOUDINARY_API_KEY,
    api_secret=settings.CLOUDINARY_API_SECRET,
    secure=True,
)

WATERMARK_TEXT = "ANAADYA | REVIEW ONLY"


class CloudinaryService:

    def upload_review_image(
        self,
        image_bytes: bytes,
        product_name: str,
        image_type: str,
        variation_idx: int,
    ) -> dict:
        """
        Upload generated image to Cloudinary review folder with watermark.
        Returns public_id and review URL.
        """
        # Sanitise product name for folder path
        safe_name = product_name.lower().replace(" ", "-").replace("/", "-")
        timestamp = int(time.time())

        folder = f"anaadya/products/{safe_name}/{image_type}/review"
        public_id = f"{safe_name}_{image_type}_{timestamp}_v{variation_idx}"

        try:
            result = cloudinary.uploader.upload(
                image_bytes,
                folder=folder,
                public_id=public_id,
                type="private",
                overwrite=False,
                # Add text watermark overlay
                transformation=[
                    {
                        "overlay": {
                            "font_family": "Arial",
                            "font_size": 28,
                            "font_weight": "bold",
                            "text": WATERMARK_TEXT,
                        },
                        "color": "#FFFFFF",
                        "opacity": 30,
                        "gravity": "center",
                        "angle": -25,
                    }
                ],
            )
            return {
                "public_id": result["public_id"],
                "review_url": result["secure_url"],
                "folder": folder,
            }
        except Exception as e:
            # Fallback: upload without watermark transformation if it fails
            print(f"[Cloudinary] Watermark upload failed, trying without: {e}")
            result = cloudinary.uploader.upload(
                image_bytes,
                folder=folder,
                public_id=public_id,
                type="private",
                overwrite=False,
            )
            return {
                "public_id": result["public_id"],
                "review_url": result["secure_url"],
                "folder": folder,
            }

    def upload_approved_image(
        self,
        image_bytes: bytes,
        product_name: str,
        image_type: str,
        rotation_slot: str = None,
    ) -> dict:
        """
        Upload clean (no watermark) approved image to approved folder.
        """
        safe_name = product_name.lower().replace(" ", "-").replace("/", "-")
        timestamp = int(time.time())
        slot_suffix = f"_{rotation_slot}" if rotation_slot else ""

        folder = f"anaadya/products/{safe_name}/{image_type}/approved"
        public_id = f"{safe_name}_{image_type}_{timestamp}{slot_suffix}_approved"

        result = cloudinary.uploader.upload(
            image_bytes,
            folder=folder,
            public_id=public_id,
            type="private",
            overwrite=False,
        )

        return {
            "public_id": result["public_id"],
            "approved_url": result["secure_url"],
            "folder": folder,
        }

    def get_signed_download_url(
        self,
        public_id: str,
        expires_in_seconds: int = 3600,
    ) -> str:
        """Generate a signed private download URL that expires."""
        return cloudinary.utils.private_download_url(
            public_id,
            format="jpg",
            expires_at=int(time.time()) + expires_in_seconds,
        )

    def read_json(self, public_id: str) -> dict:
        """Read a JSON file stored as Cloudinary raw resource."""
        try:
            resource = cloudinary.api.resource(
                public_id,
                resource_type="raw",
                type="private",
            )
            response = httpx.get(resource["secure_url"], timeout=10)
            return json.loads(response.text)
        except Exception as e:
            raise FileNotFoundError(f"Could not read {public_id}: {e}")

    def write_json(self, public_id: str, data: dict):
        """Write a JSON file to Cloudinary as a raw private resource."""
        json_bytes = json.dumps(data, indent=2).encode("utf-8")
        cloudinary.uploader.upload(
            json_bytes,
            public_id=public_id,
            resource_type="raw",
            type="private",
            overwrite=True,
        )

    def generate_file_name(
        self,
        product_name: str,
        image_type: str,
        rotation_slot: str = None,
    ) -> str:
        """Generate a clean, descriptive file name."""
        from datetime import datetime
        safe_name = product_name.lower().replace(" ", "-").replace("/", "-")
        date_str = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        slot_part = f"_slot{rotation_slot}" if rotation_slot else ""
        return f"anaadya_{safe_name}_{image_type}{slot_part}_{date_str}.jpg"


# Singleton instance
cloudinary_service = CloudinaryService()
