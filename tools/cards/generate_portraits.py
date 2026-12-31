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
NAMES = ["mother", "hunter", "frost", "tavern", "fire", "brawler"]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:] or NAMES:
        portrait = importlib.import_module(f"portrait_{name}")
        art = Art(*SIZE, portrait.RAMPS)
        portrait.draw(art)
        art.image().save(OUT / f"succubus_{name}.png")
