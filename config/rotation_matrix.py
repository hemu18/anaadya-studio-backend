"""
Anaadya Studio — Rotation Matrix
Follows Anaadya Photography SOP v1.1 Section 4.1
"""

ROTATION_MATRIX = [
    {
        "slot": "A",
        "complexion": "Medium",
        "outfit": "Kerala Kasavu saree",
        "hairstyle": "Braided bun",
    },
    {
        "slot": "B",
        "complexion": "Fair",
        "outfit": "Banarasi silk saree",
        "hairstyle": "Open curls",
    },
    {
        "slot": "C",
        "complexion": "Deep brown",
        "outfit": "Mysore silk saree",
        "hairstyle": "Sleek ponytail",
    },
    {
        "slot": "D",
        "complexion": "Wheatish",
        "outfit": "Organza saree",
        "hairstyle": "Half-up half-down style",
    },
    {
        "slot": "E",
        "complexion": "Golden brown",
        "outfit": "Kanjivaram silk saree",
        "hairstyle": "Long traditional braid",
    },
    {
        "slot": "F",
        "complexion": "Dusky",
        "outfit": "Festive lehenga choli",
        "hairstyle": "Textured bun",
    },
    {
        "slot": "G",
        "complexion": "Light medium",
        "outfit": "Contemporary handloom saree",
        "hairstyle": "Side braid",
    },
    {
        "slot": "H",
        "complexion": "Rich brown",
        "outfit": "Cotton silk Anarkali suit",
        "hairstyle": "Bob cut",
    },
    {
        "slot": "I",
        "complexion": "Warm beige",
        "outfit": "Chanderi silk saree",
        "hairstyle": "Loose side braid",
    },
    {
        "slot": "J",
        "complexion": "Medium dark",
        "outfit": "Patola silk saree",
        "hairstyle": "French twist updo",
    },
]

SLOT_MAP = {s["slot"]: s for s in ROTATION_MATRIX}
