"""
Anaadya Studio - Landmark Detection
Fixed-proportion placement for gpt-image-1 1024x1536 portraits.
No external dependencies - fully reliable.
"""
from PIL import Image


class LandmarkDetector:

    def detect_face_landmarks(self, image: Image.Image) -> dict:
        """
        Fixed proportions calibrated for gpt-image-1 1024x1536 portrait.
        Face centred, occupies top 50% of image.
        """
        w, h = image.size
        return self._estimate_positions(w, h)

    def _estimate_positions(self, w: int, h: int) -> dict:
        """
        Calibrated for gpt-image-1 portrait composition.
        Face: centred, top 50% of image.
        Ears: ~20% from each edge, ~35% from top.
        """
        face_top = int(h * 0.04)
        face_bottom = int(h * 0.50)
        face_center_x = w // 2
        face_height = face_bottom - face_top
        face_width = int(w * 0.42)

        ear_y = int(h * 0.43)
        left_x = int(w * 0.25)
        right_x = int(w * 0.75)

        chin_y = int(h * 0.50)
        neck_y = int(h * 0.57)

        return {
            "left_earlobe": (left_x, ear_y),
            "right_earlobe": (right_x, ear_y),
            "chin": (chin_y, chin_y),
            "neck_center": (face_center_x, neck_y),
            "forehead_center": (face_center_x, int(h * 0.07)),
            "nose_tip": (face_center_x, int(h * 0.30)),
            "face_height_px": face_height,
            "face_width_px": face_width,
            "image_width": w,
            "image_height": h,
        }

    def get_earring_scale(self, landmarks: dict, real_length_cm: float) -> float:
        if not real_length_cm:
            return 0.0
        face_height_px = landmarks.get("face_height_px", 200)
        px_per_cm = face_height_px / 23.0
        return real_length_cm * px_per_cm

    def get_necklace_scale(self, landmarks: dict, real_width_cm: float) -> float:
        if not real_width_cm:
            return 0.0
        face_height_px = landmarks.get("face_height_px", 200)
        px_per_cm = face_height_px / 23.0
        return real_width_cm * px_per_cm


landmark_detector = LandmarkDetector()
