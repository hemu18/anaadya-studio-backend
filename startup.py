"""
Pre-download rembg model at startup so first request is not slow
"""
import os
os.environ["U2NET_HOME"] = "/tmp/rembg_models"

from rembg import remove
from PIL import Image
from io import BytesIO
import numpy as np

print("[Startup] Pre-loading rembg model...")
# Create a tiny test image to trigger model download
test_img = Image.new("RGB", (10, 10), color=(255, 255, 255))
buf = BytesIO()
test_img.save(buf, format="PNG")
remove(buf.getvalue())
print("[Startup] rembg model loaded successfully")
