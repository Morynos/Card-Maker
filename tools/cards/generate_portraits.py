#!/usr/bin/env python3
"""Rysuje portrety kart (144×132 px, dokładnie okienko z card_front.png) do assets/cards.

    uv run --with pillow --with numpy --with scipy tools/cards/generate_portraits.py [nazwa...]
"""

import importlib
import sys
from pathlib import Path

from pixel_art import Art

OUT = Path(__file__).resolve().parents[2] / "assets/cards"
SIZE = (144, 132)
# Nazwa pliku karty -> moduł z rysunkiem
PORTRAITS = {
    "succubus_mother": "portrait_mother",
    "succubus_hunter": "portrait_hunter",
    "succubus_frost": "portrait_frost",
    "succubus_tavern": "portrait_tavern",
    "succubus_fire": "portrait_fire",
    "succubus_brawler": "portrait_brawler",
    "frost_elemental": "portrait_elemental",
    "frost_wolf": "portrait_wolf",
    "frost_goblin_eskimo": "portrait_goblin_eskimo",
    "frost_witch": "portrait_witch",
    "frost_king": "portrait_king",
    "goblin_steward": "portrait_steward",
    "zombie_porter": "portrait_porter",
    "keen_gardener": "portrait_gardener",
    "bodyguard": "portrait_bodyguard",
    "pushover": "portrait_pushover",
    "diver": "portrait_diver",
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:] or PORTRAITS:
        portrait = importlib.import_module(PORTRAITS[name])
        art = Art(*SIZE, portrait.RAMPS)
        portrait.draw(art)
        art.image().save(OUT / f"{name}.png")
