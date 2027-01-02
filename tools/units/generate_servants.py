#!/usr/bin/env python3
"""Składa modele sześciu Sługusów i Majordomusa na planszę walki oraz ich pociski.

Rysunki postaci są w servants_art.py i majordomus_art.py, zapis atlasów i scen w unit_export.py.

    uv run --with pillow --with numpy --with scipy tools/units/generate_servants.py [--preview arkusz.png]
"""

import argparse
from pathlib import Path

from majordomus_art import Majordomus
from servants_art import CHARACTERS
from unit_export import EFFECTS, build_effect, save_characters, save_preview

EFFECT_INK = {
    ".": None,
    "p": "2a0c5a", "P": "5a22a8", "m": "8c48ec", "M": "b888ff", "w": "e0c8ff", "W": "ffffff",
    "k": "1a0e08", "b": "7a4e28", "B": "a87840", "g": "dcac48", "s": "263844", "S": "84a0a8", "l": "bcd4d4",
    "v": "0a0612", "V": "1c1030", "u": "3a1c60", "U": "7c40c0", "L": "c890ff",
}
EFFECT_ART = {
    # Magiczny pocisk z księgi
    "arcane_bolt": """
        .....pppp......
        .ppppPmmPppp...
        pPPmPPmMMmmPp..
        .ppPmmMwWWwMmp.
        PPmmMMwWWWWWwMp
        .ppPmmMwWWwMmp.
        pPPmPPmMMmmPp..
        .ppppPmmPppp...
        .....pppp......
    """,
    "harpoon": """
        ...............ssss...
        ................slls..
        kkkkkkkkkkkkkkkkgsSlls
        kBBBBBBBBBBBBBBggSllll
        kbbbbbbbbbbbbbbbgsSlls
        kkkkkkkkkkkkkkkksslls.
        ...............ssss...
    """,
    # Dłoń z cienia: wyrasta z ziemi i chwyta; środek dołu to podstawa
    "shadow_hand": """
        ......vv...vv.......
        .vv..vVUv.vVUv......
        vVUv.vVUv.vVUv..vv..
        vVUv.vVuv.vVuv.vVUv.
        .vVuvvVuv.vVuvvVuv..
        .vVVuvVVuvVVuvvVuv..
        ..vVVVVVVVVVVvVVuv..
        ..vVVVVVVVVVVVVVv...
        vvvVVVUVVVUVVVVv....
        vULvVVVVVVVVVVv.....
        .vVUVVVUUUVVVv......
        ..vVVVVVVVVVVv......
        ...vVVVVVVVVv.......
        ....vVVVVVVv........
        ....vuVVVVVv........
        ....vuVVVVv.........
        ....vuVVVVv.........
        ...vuVVVVVv.........
        ...vuVVVVVVv........
        ..vuVVVVVVVVv.......
    """,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", type=Path, help="zapisz też powiększony arkusz do oceny")
    parser.add_argument("--zoom", type=int, default=4)
    args = parser.parse_args()
    atlases = save_characters(CHARACTERS | {"majordomus": Majordomus}, "servants")
    for name, art in EFFECT_ART.items():
        build_effect(art, EFFECT_INK).save(EFFECTS / f"{name}.png")
    if args.preview:
        save_preview({name: atlas for name, atlas in atlases.items() if name != "majordomus"}, args.preview, args.zoom)
        save_preview({"majordomus": atlases["majordomus"]}, args.preview.with_stem(args.preview.stem + "_majordomus"), max(1, args.zoom // 2))


if __name__ == "__main__":
    main()
