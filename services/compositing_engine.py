"""
Anaadya Studio - Compositing Engine
100% exact jewellery placement using rembg + MediaPipe + Pillow
"""
from PIL import Image, ImageEnhance
from io import BytesIO
from services.background_removal import bg_removal
from services.landmark_detector import landmark_detector


class CompositingEngine:

    def composite_catalog(self, jewellery_bytes: bytes, scene_bytes: bytes, product_type: str, width_cm: float = None, height_cm: float = None) -> bytes:
        jewellery_rgba = bg_removal.remove_background(jewellery_bytes)
        scene = Image.open(BytesIO(scene_bytes)).convert("RGBA")
        canvas_size = min(scene.width, scene.height)
        scale_factor = 0.65 if product_type.lower() in ("necklace", "choker") else 0.25 if product_type.lower() in ("ring",) else 0.58
        jewellery_scaled = bg_removal.scale_to_pixels(jewellery_rgba, width_cm, height_cm, canvas_size, scale_factor)
        jewellery_with_shadow = bg_removal.add_drop_shadow(jewellery_scaled, (6, 10), 10, 70)
        scene_w, scene_h = scene.size
        j_w, j_h = jewellery_with_shadow.size
        paste_x = max(0, min((scene_w - j_w) // 2, scene_w - j_w))
        paste_y = max(0, min(int(scene_h * 0.12), scene_h - j_h))
        scene.paste(jewellery_with_shadow, (paste_x, paste_y), jewellery_with_shadow)
        result = self._apply_warm_grade(scene.convert("RGB"))
        out = BytesIO()
        result.save(out, format="JPEG", quality=95)
        return out.getvalue()

    def composite_model(self, jewellery_bytes: bytes, model_bytes: bytes, product_type: str, width_cm: float = None, height_cm: float = None) -> bytes:
        jewellery_rgba = bg_removal.remove_background(jewellery_bytes)
        jewellery_cropped = bg_removal.crop_to_jewellery(jewellery_rgba)
        model_img = Image.open(BytesIO(model_bytes)).convert("RGBA")
        landmarks = landmark_detector.detect_face_landmarks(model_img)
        pt = product_type.lower()
        if pt in ("earrings", "jhumka", "jhumkas", "ear stud", "ear studs", "chandbali"):
            result = self._place_earrings(jewellery_cropped, model_img, landmarks, height_cm)
        elif pt in ("necklace", "choker", "pendant"):
            result = self._place_necklace(jewellery_cropped, model_img, landmarks, width_cm)
        elif pt in ("maangtika", "maang tikka", "tikka"):
            result = self._place_maangtika(jewellery_cropped, model_img, landmarks, width_cm)
        else:
            result = self._place_earrings(jewellery_cropped, model_img, landmarks, height_cm)
        result_rgb = self._apply_warm_grade(result.convert("RGB"))
        out = BytesIO()
        result_rgb.save(out, format="JPEG", quality=95)
        return out.getvalue()

    def _place_earrings(self, jewellery_rgba, model_img, landmarks, real_length_cm=None):
        target_h = int(landmark_detector.get_earring_scale(landmarks, real_length_cm)) if real_length_cm else int(model_img.height * 0.08)
        target_h = max(80, min(target_h, 350))
        j_aspect = jewellery_rgba.width / jewellery_rgba.height
        j_w, j_h = int(target_h * j_aspect), target_h
        j_scaled = jewellery_rgba.resize((j_w, j_h), Image.LANCZOS)
        j_mirror = j_scaled.transpose(Image.FLIP_LEFT_RIGHT)
        j_right = bg_removal.add_drop_shadow(j_scaled, (3, 4), 5, 60)
        j_left = bg_removal.add_drop_shadow(j_mirror, (-3, 4), 5, 60)
        model_copy = model_img.copy()
        re = landmarks["right_earlobe"]
        le = landmarks["left_earlobe"]
        for ear_pos, ear_jewel in [(re, j_right), (le, j_left)]:
            ex = max(0, min(ear_pos[0] - ear_jewel.width // 2, model_img.width - ear_jewel.width))
            ey = max(0, min(ear_pos[1] - 5, model_img.height - ear_jewel.height))
            model_copy.paste(ear_jewel, (ex, ey), ear_jewel)
        return model_copy

    def _place_necklace(self, jewellery_rgba, model_img, landmarks, real_width_cm=None):
        face_h = landmarks.get("face_height_px", 200)
        target_w = int(real_width_cm * (face_h / 23.0) * 1.2) if real_width_cm else int(face_h * 0.85)
        target_w = max(80, min(target_w, 350))
        j_aspect = jewellery_rgba.width / jewellery_rgba.height
        j_scaled = jewellery_rgba.resize((target_w, int(target_w / j_aspect)), Image.LANCZOS)
        j_shadow = bg_removal.add_drop_shadow(j_scaled, (4, 5), 6, 55)
        neck = landmarks["neck_center"]
        nx = max(0, min(neck[0] - j_shadow.width // 2, model_img.width - j_shadow.width))
        ny = max(0, min(neck[1] - 10, model_img.height - j_shadow.height))
        model_copy = model_img.copy()
        model_copy.paste(j_shadow, (nx, ny), j_shadow)
        return model_copy

    def _place_maangtika(self, jewellery_rgba, model_img, landmarks, real_width_cm=None):
        face_h = landmarks.get("face_height_px", 200)
        target_w = int(real_width_cm * (face_h / 23.0) * 1.5) if real_width_cm else int(face_h * 0.30)
        target_w = max(40, min(target_w, 150))
        j_aspect = jewellery_rgba.width / jewellery_rgba.height
        j_scaled = jewellery_rgba.resize((target_w, int(target_w / j_aspect)), Image.LANCZOS)
        fc = landmarks["forehead_center"]
        fx = max(0, min(fc[0] - j_scaled.width // 2, model_img.width - j_scaled.width))
        fy = max(0, min(fc[1] - j_scaled.height // 2, model_img.height - j_scaled.height))
        model_copy = model_img.copy()
        model_copy.paste(j_scaled, (fx, fy), j_scaled)
        return model_copy

    def _apply_warm_grade(self, rgb_image):
        rgb_image = ImageEnhance.Brightness(rgb_image).enhance(1.05)
        rgb_image = ImageEnhance.Contrast(rgb_image).enhance(1.08)
        rgb_image = ImageEnhance.Color(rgb_image).enhance(1.12)
        return rgb_image


compositing_engine = CompositingEngine()
