import json
from config import MATERIALS_FILE
from backend.custom_materials import get_all_custom_materials, get_custom_material_by_id


def load_materials():
    with open(MATERIALS_FILE, "r", encoding="utf-8") as f:
        materials = json.load(f)
    for m in materials:
        m["source"] = "builtin"
    return materials


def get_materials(difficulty=None):
    materials = load_materials() + get_all_custom_materials()
    if difficulty:
        materials = [m for m in materials if m["difficulty"] == difficulty]
    return materials


def get_material_by_id(material_id):
    # Check builtin first
    for m in load_materials():
        if m["id"] == material_id:
            return m
    # Then check custom
    return get_custom_material_by_id(material_id)
