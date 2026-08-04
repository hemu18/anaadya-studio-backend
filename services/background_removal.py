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
        bbox = self.get_jewellery_bounds(rgba_image)
        w, h = rgba_image.width, rgba_image.height
        pad_x = int((bbox[2] - bbox[0]) * 0.05)
        pad_y = int((bbox[3] - bbox[1]) * 0.05)
        padded = (
            max(0, bbox[0] - pad_x),
            max(0, bbox[1] - pad_y),
            min(w, bbox[2] + pad_x),
            min(h, bbox[3] + pad_y),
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
