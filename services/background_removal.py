"""
Anaadya Studio - Background Removal Service
"""
from rembg import remove
from PIL import Image, ImageFilter, ImageEnhance
from io import BytesIO


class BackgroundRemovalService:

    def remove_background(self, image_bytes: bytes) -> Image.Image:
        result_bytes = remove(image_bytes)
        return Image.open(BytesIO(result_bytes)).convert("RGBA")

    def get_jewellery_bounds(self, rgba_image: Image.Image) -> tuple:
        alpha = rgba_image.split()[3]
        bbox = alpha.getbbox()
        if not bbox:
            return (0, 0, rgba_image.width, rgba_image.height)
        return bbox

    def crop_to_jewellery(self, rgba_image: Image.Image) -> Image.Image:
        """Crop tightly to jewellery — removes stands and holders."""
        import numpy as np
        arr = np.array(rgba_image)
        alpha = arr[:, :, 3]

        # Find rows and cols where jewellery pixels exist (alpha > 128)
        rows = np.any(alpha > 128, axis=1)
        cols = np.any(alpha > 128, axis=0)

        if not rows.any() or not cols.any():
            return rgba_image

        top = np.argmax(rows)
        bottom = len(rows) - np.argmax(rows[::-1])
        left = np.argmax(cols)
        right = len(cols) - np.argmax(cols[::-1])

        # Check if bottom portion is a stand (dark narrow region)
        # Stand is typically <30% of total width at the very bottom
        h_span = bottom - top
        w_span = right - left
        bottom_20pct = int(top + h_span * 0.75)
        bottom_region = alpha[bottom_20pct:bottom, :]
        bottom_coverage = np.mean(bottom_region > 128)

        # If bottom region has very narrow coverage — it is a stand, cut it
        if bottom_coverage < 0.15:
            bottom = bottom_20pct

        pad = int(min(h_span, w_span) * 0.04)
        w, h = rgba_image.width, rgba_image.height
        padded = (
            max(0, left - pad),
            max(0, top - pad),
            min(w, right + pad),
            min(h, bottom + pad),
        )
        return rgba_image.crop(padded)

    def scale_to_pixels(self, rgba_image: Image.Image, real_width_cm: float, real_height_cm: float, target_canvas_size: int = 1024, jewellery_scale_factor: float = 0.35) -> Image.Image:
        img = self.crop_to_jewellery(rgba_image)
        if not real_width_cm or not real_height_cm:
            target_px = int(target_canvas_size * jewellery_scale_factor)
            aspect = img.width / img.height
            if aspect > 1:
                new_w, new_h = target_px, int(target_px / aspect)
            else:
                new_h, new_w = target_px, int(target_px * aspect)
            return img.resize((max(30, new_w), max(30, new_h)), Image.LANCZOS)
        canvas_cm = 30.0
        px_per_cm = target_canvas_size / canvas_cm
        target_w = int(real_width_cm * px_per_cm * jewellery_scale_factor * 3)
        target_h = int(real_height_cm * px_per_cm * jewellery_scale_factor * 3)
        return img.resize((max(50, target_w), max(50, target_h)), Image.LANCZOS)

    def add_drop_shadow(self, rgba_image: Image.Image, shadow_offset: tuple = (8, 12), shadow_blur: int = 12, shadow_opacity: int = 80) -> Image.Image:
        shadow_layer = Image.new("RGBA", (rgba_image.width + abs(shadow_offset[0]) + shadow_blur * 2, rgba_image.height + abs(shadow_offset[1]) + shadow_blur * 2), (0, 0, 0, 0))
        alpha = rgba_image.split()[3]
        shadow_mask = Image.new("RGBA", rgba_image.size, (0, 0, 0, shadow_opacity))
        shadow_mask.putalpha(alpha)
        sx = shadow_blur + max(0, shadow_offset[0])
        sy = shadow_blur + max(0, shadow_offset[1])
        shadow_layer.paste(shadow_mask, (sx, sy), shadow_mask)
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(shadow_blur))
        jx = shadow_blur + max(0, -shadow_offset[0])
        jy = shadow_blur + max(0, -shadow_offset[1])
        shadow_layer.paste(rgba_image, (jx, jy), rgba_image)
        return shadow_layer


bg_removal = BackgroundRemovalService()
