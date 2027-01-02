#!/usr/bin/env python3
"""Składa modele sześciu Sukubów na planszę walki oraz drobne grafiki efektów (pociski, ikonki).

Rysunki są w succubi_art.py. Dla każdej postaci powstaje atlas PNG (wiersze: idle, walk, attack),
SpriteFrames i scena z ustawionym pivotem u stóp. Cień i pierścień drużyny rysuje gra.

    uv run --with pillow --with numpy --with scipy tools/units/generate_succubi.py [--preview arkusz.png]
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from succubi_art import CHARACTERS
from unit_export import EFFECTS, build_effect, save_characters, save_preview

EFFECT_INK = {
    ".": None,
    # energia
    "v": "2a0c4a", "V": "6a2cb8", "p": "a45cf4", "P": "d8b0ff", "W": "ffffff",
    # ogień
    "r": "5c1612", "R": "c64414", "o": "f47c1c", "O": "ffb030", "y": "ffe07a", "Y": "fff6c8",
    # stal
    "k": "1a2630", "s": "8ca6b2", "S": "c4d8de", "b": "3a2010", "B": "8a5a30",
    # serce
    "h": "5a0c38", "H": "e23a86", "j": "ff7ab8", "J": "ffd0e8",
    # ikonki
    "n": "10131c", "g": "6f8fb4", "G": "b4cce4", "d": "ff5a4a", "D": "a82020", "t": "caa060",
}
EFFECT_ART = {
    "energy": """
        .....vvvv...
        ...vvVppVv..
        ..vVVpPPpVv.
        .VVppPWWPpv.
        VV.pPPWWWPv.
        .VVppPWWPpv.
        ..vVVpPPpVv.
        ...vvVppVv..
        .....vvvv...
    """,
    "fire": """
        .....rrrr...
        .rrrrRRRRr..
        ..rRRRooRRr.
        rrRRooOOooRr
        .rRooOyyOoRr
        rRRoOyYYyoRr
        .rRooOyyOoRr
        rrRRooOOooRr
        ..rRRRooRRr.
        .rrrrRRRRr..
        .....rrrr...
    """,
    "dagger": """
        ....k..........
        bbbbkkkkkkkkk..
        bBBBSkSSSSSSSk.
        bbbbkksssssssSk
        ....kkkkkkkkkk.
        ....k..........
    """,
    "spark": """
        ...kk...
        ..kSSk..
        .kSWWSk.
        kSWWWWSk
        kSWWWWSk
        .kSWWSk.
        ..kSSk..
        ...kk...
    """,
    "heart": """
        .hhh.hhh.
        hHjHhHHHh
        hjJjHHHHh
        hHjHHHHHh
        .hHHHHHh.
        ..hHHHh..
        ...hHh...
        ....h....
    """,
    "debuff_def": """
        nnnnnnnnn....
        nGGGGgggn....
        nGGGGgggn....
        nGGGGggnnnnn.
        nGGGGggndddn.
        nGGGGggndddn.
        .nGGGnnndddnn
        ..nGnddddddDn
        ...nnnddddDn.
        .....nnddDn..
        ......nnDn...
        .......nn....
    """,
    "debuff_atk": """
        .......nnnn..
        ......nGGGn..
        .....nGGGn...
        ....nGGGnnnn.
        .nnnGGGnndddn
        .ntnGGnnndddn
        ..ntnnnndddnn
        .nttnnddddddD
        ntn.nnnddddDn
        nn....nnddDn.
        .......nnDn..
        ........nn...
    """,
}


def build_ellipse(size: tuple[int, int], width: int | None) -> Image.Image:
    """Biała elipsa pod stopami (kolor nadaje gra): pełna albo pierścień o grubości [width]."""
    image = Image.new("RGBA", size)
    box = (0, 0, size[0] - 1, size[1] - 1)
    if width is None:
        ImageDraw.Draw(image).ellipse(box, fill="white")
    else:
        ImageDraw.Draw(image).ellipse(box, outline="white", width=width)
    return image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", type=Path, help="zapisz też powiększony arkusz do oceny")
    parser.add_argument("--zoom", type=int, default=4)
    args = parser.parse_args()
    atlases = save_characters(CHARACTERS, "succubi")
    EFFECTS.mkdir(parents=True, exist_ok=True)
    for name, art in EFFECT_ART.items():
        build_effect(art, EFFECT_INK).save(EFFECTS / f"{name}.png")
    build_ellipse((20, 8), None).save(EFFECTS / "shadow.png")
    build_ellipse((30, 12), 2).save(EFFECTS / "ring.png")
    if args.preview:
        save_preview(atlases, args.preview, args.zoom)


if __name__ == "__main__":
    main()
