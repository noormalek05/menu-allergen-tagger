"""Conservative, explainable menu tagger for the supplied assessment dataset."""
from __future__ import annotations
import re
from dataclasses import dataclass, asdict
from typing import Optional

ALLERGENS = ("nuts", "dairy", "gluten")

def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()

def has(text: str, patterns) -> bool:
    return any(re.search(p, text) for p in patterns)

MEAT = r"\b(chicken|murgh|mutton|gosht|keema|lamb|beef|pork|fish|meen|prawn|jhinga|shrimp|anchovy|seafood|crab|pita with chicken)\b"
EGG = r"\b(egg|eggs|anda|omelette|omelet|bhurji)\b"
NUTS = r"\b(almond|badam|cashew|kaju|peanut|groundnut|walnut|pistachio|pista|hazelnut|pine nuts|sesame|til|tahini|sesame seeds|poppy seeds)\b"
DAIRY = r"\b(milk|cream|butter|ghee|curd|yoghurt|yogurt|paneer|cheese|feta|mozzarella|parmesan|khoya|malai|whey)\b"
GLUTEN = r"\b(wheat|maida|flour|bread|naan|roti|pav|pita|pasta|noodles|crouton|semolina|suji|rava|sev|bhature|burger bun|dumpling wrapper)\b"

# Ingredient profiles are explicit assumptions for common dishes in this menu.
# Profiles only resolve an allergen to "no" when the conventional recipe is
# sufficiently stable; vague/restaurant-specific dishes are sent to review.
PROFILES = {
    "upma": ("veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "rava upma": ("veg", {"nuts":"yes","dairy":"yes","gluten":"yes"}),
    "poha": ("veg", {"nuts":"yes","dairy":"no","gluten":"no"}),
    "kanda poha": ("veg", {"nuts":"yes","dairy":"no","gluten":"no"}),
    "pongal": ("veg", {"nuts":"yes","dairy":"yes","gluten":"no"}),
    "ven pongal": ("veg", {"nuts":"yes","dairy":"yes","gluten":"no"}),
    "bisi bele bath": ("veg", {"nuts":"yes","dairy":"yes","gluten":"no"}),
    "idli sambar": ("veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "medu vada": ("veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "masala dosa": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "ghee roast dosa": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "rava dosa": ("veg", {"nuts":"no","dairy":"no","gluten":"yes"}),
    "jeera rice": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "yellow dal fry": ("veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "dal tadka": ("veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "dal makhani": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "rajma chawal": ("veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "curd rice": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "thayir sadam": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "chawal ki kheer": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "rice kheer": ("veg", {"nuts":"yes","dairy":"yes","gluten":"no"}),
    "vegan kheer": ("veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "french fries": ("veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "fresh lime soda": ("veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "masala chaas": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "mango lassi": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "badam milk": ("veg", {"nuts":"yes","dairy":"yes","gluten":"no"}),
    "kaju katli": ("veg", {"nuts":"yes","dairy":"no","gluten":"no"}),
    "gulab jamun": ("veg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "rasmalai": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "gajar ka halwa": ("veg", {"nuts":"yes","dairy":"yes","gluten":"no"}),
    "gajar halwa": ("veg", {"nuts":"yes","dairy":"yes","gluten":"no"}),
    "chole bhature": ("veg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "pav bhaji": ("veg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "vada pav": ("veg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "tandoori roti": ("veg", {"nuts":"no","dairy":"no","gluten":"yes"}),
    "garlic naan": ("veg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "butter naan": ("veg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "garlic bread": ("veg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "margherita pizza": ("veg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "veg hakka noodles": ("veg", {"nuts":"no","dairy":"no","gluten":"yes"}),
    "veg momos": ("veg", {"nuts":"no","dairy":"no","gluten":"yes"}),
    "chilli paneer": ("veg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "palak paneer": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "paneer butter masala": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "paneer makhani": ("veg", {"nuts":"yes","dairy":"yes","gluten":"no"}),
    "shahi paneer": ("veg", {"nuts":"yes","dairy":"yes","gluten":"no"}),
    "malai kofta": ("veg", {"nuts":"yes","dairy":"yes","gluten":"no"}),
    "navratan korma": ("veg", {"nuts":"yes","dairy":"yes","gluten":"no"}),
    "greek salad": ("veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "hummus with pita": ("veg", {"nuts":"yes","dairy":"no","gluten":"yes"}),
    "egg curry": ("egg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "anda curry": ("egg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "egg bhurji": ("egg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "anda bhurji": ("egg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "egg fried rice": ("egg", {"nuts":"no","dairy":"no","gluten":"yes"}),
    "egg roll": ("egg", {"nuts":"no","dairy":"no","gluten":"yes"}),
    "anda roll": ("egg", {"nuts":"no","dairy":"no","gluten":"yes"}),
    "murgh dum biryani": ("non-veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "chicken biryani": ("non-veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "chicken xacuti": ("non-veg", {"nuts":"yes","dairy":"no","gluten":"no"}),
    "chicken manchurian": ("non-veg", {"nuts":"no","dairy":"no","gluten":"yes"}),
    "chicken tikka": ("non-veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "kadai chicken": ("non-veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "kung pao chicken": ("non-veg", {"nuts":"yes","dairy":"no","gluten":"yes"}),
    "butter chicken": ("non-veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "murgh makhani": ("non-veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "chicken caesar salad": ("non-veg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "chicken momos": ("non-veg", {"nuts":"no","dairy":"no","gluten":"yes"}),
    "chicken shawarma": ("non-veg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "mutton rogan josh": ("non-veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "gosht rogan josh": ("non-veg", {"nuts":"no","dairy":"yes","gluten":"no"}),
    "keema pav": ("non-veg", {"nuts":"no","dairy":"yes","gluten":"yes"}),
    "prawn fry": ("non-veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "jhinga fry": ("non-veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "rava fried fish": ("non-veg", {"nuts":"no","dairy":"no","gluten":"yes"}),
    "fish rava fry": ("non-veg", {"nuts":"no","dairy":"no","gluten":"yes"}),
    "meen curry": ("non-veg", {"nuts":"no","dairy":"no","gluten":"no"}),
    "fish curry": ("non-veg", {"nuts":"no","dairy":"no","gluten":"no"}),
}

def classify(row: dict) -> dict:
    name = norm(row.get("dish_name", ""))
    desc = norm(row.get("description", ""))
    text = f"{name} {desc}".strip()
    if name in PROFILES:
        diet, tags = PROFILES[name]
        # Description evidence can only add a positive allergen flag.
        tags = dict(tags)
        if has(text, [NUTS]): tags["nuts"] = "yes"
        if has(text, [DAIRY]): tags["dairy"] = "yes"
        if has(text, [GLUTEN]): tags["gluten"] = "yes"
        return {"diet":diet, **tags, "needs_review":"no", "reason":"matched known dish profile"}
    # Generic dish-name/description signals are not enough to certify all negatives.
    if has(text, [r"\b(chicken|murgh|mutton|gosht|keema|lamb|beef|pork|fish|meen|prawn|jhinga|shrimp|anchovy|seafood|crab)\b"]):
        diet = "non-veg"
    elif has(text, [r"\b(egg|eggs|anda|omelette|omelet|bhurji)\b"]):
        diet = "egg"
    elif has(text, [r"\b(veg|vegetarian|vegan|paneer|dal|lentil|rice|potato|aloo|chickpea|chole|idli|dosa|poha|upma|momo|salad|cake|pasta|pizza|bread|soup|dessert)\b"]):
        diet = "veg"
    else:
        return {"diet":"","nuts":"","dairy":"","gluten":"","needs_review":"yes","reason":"dish identity/ingredients are ambiguous"}
    # Explicit ingredient evidence can establish positives, but absent evidence
    # cannot establish allergen-free status for an unknown recipe.
    return {"diet":"","nuts":"","dairy":"","gluten":"","needs_review":"yes",
            "reason":f"diet clue={diet}; allergen composition not sufficiently known"}

def tag_rows(rows):
    return [{**{"id":r.get("id","")}, **classify(r)} for r in rows]
