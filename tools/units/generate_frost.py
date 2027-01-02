#!/usr/bin/env python3
"""Składa modele pięciu Lodowych na planszę walki, ich pociski i grafiki zamrożenia.

Rysunki postaci są w frost_art.py, zapis atlasów i scen w unit_export.py.

    uv run --with pillow --with numpy --with scipy tools/units/generate_frost.py [--preview arkusz.png]
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from frost_art import CHARACTERS
from unit_export import EFFECTS, build_effect, save_characters, save_preview

EFFECT_INK = {
    ".": None,
    "r": "7c1c10", "R": "e04a18", "o": "ff8420", "O": "ffb834", "y": "ffe468", "Y": "fffce0", "k": "2a1808", "b": "926020", "B": "e8c060",
    "i": "0e3c5c", "I": "1e7098", "c": "3ca8c8", "C": "7adce8", "w": "b8f6f6", "W": "ffffff",
}
EFFECT_ART = {
    # Rozżarzona śruba z piecyka w ogonie iskier
    "flame_shot": """
        ...rrrr......
        .rrRRRoorr...
        r..RooOOoorr.
        .rRooOyyyOoRr
        rRooOyYYYYyOR
        .rRooOyyyOoRr
        r..RooOOoorr.
        .rrRRRoorr...
        ...rrrr......
    """,
    "ice_bolt": """
        ....iiii.......
        iii.iCCCiii....
        .iCCiIcCwCCiii.
        iiIcccCCwwWWWCi
        .iccIIcCCwCCiii
        iii.iIccIiii...
        ....iiii.......
    """,
    "ice_shard": """
        ..i.
        .iWi
        iwCi
        iCIi
        .ii.
    """,
}


def build_ice_block(cracks: int) -> Image.Image:
    """Półprzezroczysta bryła lodu na całą jednostkę: widać przez nią postać. Środek dołu to stopy."""
    image = Image.new("RGBA", (40, 50))
    draw = ImageDraw.Draw(image)
    outline = [(4, 47), (1, 34), (4, 18), (10, 10), (13, 3), (19, 7), (26, 1), (31, 11), (36, 20), (38, 35), (35, 47), (20, 49)]
    middle = (19, 27)
    shades = [(40, 160, 232, 70), (80, 200, 248, 62), (130, 226, 255, 70), (200, 246, 255, 84), (110, 216, 255, 66), (60, 180, 240, 62)]
    for i, point in enumerate(outline):
        after = outline[(i + 1) % len(outline)]
        draw.polygon([point, after, middle], fill=shades[(i * 2 + i // 3) % len(shades)])
    for i, point in enumerate(outline):
        if i % 2:
            draw.line([point, middle], fill=(190, 242, 255, 96))
    draw.line([*outline, outline[0]], fill=(70, 176, 224, 240))
    for line in ([(6, 20), (11, 12), (14, 6)], [(4, 34), (6, 22)], [(28, 5), (32, 14)]):
        draw.line(line, fill=(255, 255, 255, 235))
    # Kryształy u stóp są gęstsze niż reszta bryły
    for x, height, width in [(3, 13, 6), (36, 15, 6), (10, 9, 6), (29, 10, 6), (19, 7, 7)]:
        tip = (x + (x - 19) * 0.1, 48 - height)
        draw.polygon([(x - width / 2, 49), tip, (x + width / 2, 49)], fill=(120, 218, 248, 190), outline=(34, 120, 176, 255))
        draw.line([(x - 1, 46), (tip[0], tip[1] + 2)], fill=(255, 255, 255, 235))
    marks = [[(19, 27), (14, 20), (16, 14), (11, 9)], [(19, 27), (26, 31), (25, 38), (31, 44)], [(19, 27), (27, 20), (32, 21)], [(19, 27), (12, 33), (7, 32)], [(14, 20), (8, 22)], [(26, 31), (34, 30)], [(25, 38), (18, 43)]]
    for mark in marks[:cracks]:
        draw.line([(x + 1, y) for x, y in mark], fill=(28, 88, 132, 220))
        draw.line(mark, fill=(255, 255, 255, 255))
    return image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", type=Path, help="zapisz też powiększony arkusz do oceny")
    parser.add_argument("--zoom", type=int, default=4)
    args = parser.parse_args()
    atlases = save_characters(CHARACTERS, "frost")
    for name, art in EFFECT_ART.items():
        build_effect(art, EFFECT_INK).save(EFFECTS / f"{name}.png")
    for stage, cracks in enumerate((0, 3, 7)):
        build_ice_block(cracks).save(EFFECTS / f"ice_block_{stage}.png")
    if args.preview:
        save_preview(atlases, args.preview, args.zoom)


if __name__ == "__main__":
    main()
