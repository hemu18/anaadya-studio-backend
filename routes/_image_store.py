"""
In-memory image store for V1.
Holds uploaded image bytes per session token until generation.
V2: Replace with Redis or temporary S3 storage.
"""
image_store: dict = {}
generation_store: dict = {}  # Holds generated variation data per session
