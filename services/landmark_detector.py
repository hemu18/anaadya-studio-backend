"""
Anaadya Studio - Landmark Detection Service
"""
import mediapipe as mp
import numpy as np
from PIL import Image
from io import BytesIO


class LandmarkDetector:

    def __init__(self):
        self._face_mesh = None

    @property
    def face_mesh(self):
        if self._face_mesh is None:
            self._face_mesh = mp.solutions.face_mesh.FaceMesh(static_image_mode=True, max_num_faces=1, refine_landmarks=True, min_detection_confidence=0.5)
        return self._face_mesh

    def detect_face_landmarks(self, image: Image.Image) -> dict:
        np_image = np.array(image.convert("RGB"))
        h, w = np_image.shape[:2]
        results = self.face_mesh.process(np_image)
        if not results.multi_face_landmarks:
            return self._estimate_positions(w, h)
        landmarks = results.multi_face_landmarks[0].landmark

        def lm(idx):
            pt = landmarks[idx]
            return (int(pt.x * w), int(pt.y * h))

        left_ear = lm(234)
        right_ear = lm(454)
        left_earlobe = (left_ear[0] - 8, left_ear[1] + 20)
        right_earlobe = (right_ear[0] + 8, right_ear[1] + 20)
        chin = lm(152)
        forehead = lm(10)
        neck_x = chin[0]
        neck_y = chin[1] + int((chin[1] - forehead[1]) * 0.3)
        forehead_center = lm(10)
        maangtika_pos = (forehead_center[0], forehead_center[1] + 15)
        return {
            "left_earlobe": left_earlobe,
            "right_earlobe": right_earlobe,
            "chin": chin,
            "neck_center": (neck_x, neck_y),
            "forehead_center": maangtika_pos,
            "nose_tip": lm(1),
            "face_height_px": abs(chin[1] - forehead[1]),
            "image_width": w,
            "image_height": h,
        }

    def _estimate_positions(self, w: int, h: int) -> dict:
        face_top = int(h * 0.05)
        face_bottom = int(h * 0.55)
        face_center_x = w // 2
        face_height = face_bottom - face_top
        ear_y = face_top + int(face_height * 0.55)
        return {
            "left_earlobe": (face_center_x - int(w * 0.18), ear_y),
            "right_earlobe": (face_center_x + int(w * 0.18), ear_y),
            "chin": (face_center_x, face_bottom),
            "neck_center": (face_center_x, face_bottom + int(face_height * 0.2)),
            "forehead_center": (face_center_x, face_top + 20),
            "nose_tip": (face_center_x, face_top + int(face_height * 0.5)),
            "face_height_px": face_height,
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
