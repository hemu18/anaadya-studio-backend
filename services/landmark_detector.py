"""
Anaadya Studio - Landmark Detection Service
Uses OpenCV DNN face detector (headless compatible)
"""
import cv2
import numpy as np
from PIL import Image
from io import BytesIO


class LandmarkDetector:

    def detect_face_landmarks(self, image: Image.Image) -> dict:
        np_image = np.array(image.convert("RGB"))
        h, w = np_image.shape[:2]

        # Use OpenCV Haar cascade (no external libs needed)
        gray = cv2.cvtColor(np_image, cv2.COLOR_RGB2GRAY)
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        faces = face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80)
        )

        if len(faces) == 0:
            return self._estimate_positions(w, h)

        # Use largest detected face
        x, y, fw, fh = max(faces, key=lambda f: f[2] * f[3])

        face_center_x = x + fw // 2
        face_top = y
        face_bottom = y + fh
        face_height = fh

        # Ear lobes: sides of face at 60% down from top
        ear_y = y + int(fh * 0.60)
        left_earlobe = (x - int(fw * 0.12), ear_y)
        right_earlobe = (x + fw + int(fw * 0.08), ear_y)

        # Chin: bottom of face bounding box
        chin = (face_center_x, face_bottom)

        # Neck: below chin
        neck_y = face_bottom + int(fh * 0.25)
        neck_center = (face_center_x, neck_y)

        # Forehead center: top area
        forehead_center = (face_center_x, y + int(fh * 0.08))

        return {
            "left_earlobe": left_earlobe,
            "right_earlobe": right_earlobe,
            "chin": chin,
            "neck_center": neck_center,
            "forehead_center": forehead_center,
            "nose_tip": (face_center_x, y + int(fh * 0.55)),
            "face_height_px": face_height,
            "face_width_px": fw,
            "image_width": w,
            "image_height": h,
        }

    def _estimate_positions(self, w: int, h: int) -> dict:
        face_top = int(h * 0.05)
        face_bottom = int(h * 0.55)
        face_center_x = w // 2
        face_height = face_bottom - face_top
        ear_y = face_top + int(face_height * 0.52)
        return {
            "left_earlobe": (face_center_x - int(w * 0.22), ear_y),
            "right_earlobe": (face_center_x + int(w * 0.22), ear_y),
            "chin": (face_center_x, face_bottom),
            "neck_center": (face_center_x, face_bottom + int(face_height * 0.2)),
            "forehead_center": (face_center_x, face_top + 20),
            "nose_tip": (face_center_x, face_top + int(face_height * 0.5)),
            "face_height_px": face_height,
            "face_width_px": int(w * 0.36),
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
