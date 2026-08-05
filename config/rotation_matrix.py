"""
Anaadya Studio — Rotation Matrix V2
All hairstyles guarantee ear visibility for compositing.
"""

ROTATION_MATRIX = [
    {"slot": "A", "complexion": "Medium", "outfit": "Kerala Kasavu saree", "hairstyle": "Sleek low bun with centre parting — both ears fully exposed"},
    {"slot": "B", "complexion": "Fair", "outfit": "Banarasi silk saree", "hairstyle": "High tight bun with jasmine flowers — both ears fully exposed"},
    {"slot": "C", "complexion": "Deep brown", "outfit": "Mysore silk saree", "hairstyle": "Sleek ponytail pulled back tightly — both ears fully exposed"},
    {"slot": "D", "complexion": "Wheatish", "outfit": "Organza saree", "hairstyle": "French twist updo — both ears fully exposed"},
    {"slot": "E", "complexion": "Golden brown", "outfit": "Kanjivaram silk saree", "hairstyle": "Traditional braid over one shoulder — both ears fully exposed"},
    {"slot": "F", "complexion": "Dusky", "outfit": "Festive lehenga choli", "hairstyle": "Braided updo pinned at back — both ears fully exposed"},
    {"slot": "G", "complexion": "Light medium", "outfit": "Contemporary handloom saree", "hairstyle": "Sleek chignon swept back — both ears fully exposed"},
    {"slot": "H", "complexion": "Rich brown", "outfit": "Cotton silk Anarkali suit", "hairstyle": "Low twisted bun — both ears fully exposed"},
    {"slot": "I", "complexion": "Warm beige", "outfit": "Chanderi silk saree", "hairstyle": "Tight rope braid at nape — both ears fully exposed"},
    {"slot": "J", "complexion": "Medium dark", "outfit": "Patola silk saree", "hairstyle": "Classic ballet bun — both ears fully exposed"},
]

SLOT_MAP = {s["slot"]: s for s in ROTATION_MATRIX}
