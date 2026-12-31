#!/usr/bin/env python3
"""Składa modele sześciu Sukubów na planszę walki oraz drobne grafiki efektów (pociski, ikonki).

Rysunki są w succubi_art.py. Dla każdej postaci powstaje atlas PNG (wiersze: idle, walk, attack),
SpriteFrames i scena z ustawionym pivotem u stóp. Cień i pierścień drużyny rysuje gra.

    uv run --with pillow --with numpy --with scipy tools/units/generate_succubi.py [--preview arkusz.png]
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from pixel_figure import grid
from succubi_art import CHARACTERS, PIVOT, POSES, SIZE

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/units/succubi"
EFFECTS = ROOT / "assets/units/effects"
RES = "res://assets/units/succubi"
SCALE = 3  # powiększenie na planszy, tylko całkowite
# Czasy klatek w sekundach; drugą klatką ataku jest cios (BattleUnitSprite czeka z trafieniem na nią).
CLIPS = {"idle": ([0.45, 0.45], True), "walk": ([0.1] * 4, True), "attack": ([0.12, 0.14, 0.12], False)}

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


def build_effect(text: str) -> Image.Image:
    art = grid(text)
    image = Image.new("RGBA", (len(art[0]), len(art)))
    for y, line in enumerate(art):
        for x, mark in enumerate(line):
            if EFFECT_INK[mark]:
                image.putpixel((x, y), tuple(bytes.fromhex(EFFECT_INK[mark])) + (255,))
    return image


def build_ellipse(size: tuple[int, int], width: int | None) -> Image.Image:
    """Biała elipsa pod stopami (kolor nadaje gra): pełna albo pierścień o grubości [width]."""
    image = Image.new("RGBA", size)
    box = (0, 0, size[0] - 1, size[1] - 1)
    if width is None:
        ImageDraw.Draw(image).ellipse(box, fill="white")
    else:
        ImageDraw.Draw(image).ellipse(box, outline="white", width=width)
    return image


def build_atlas(character) -> Image.Image:
    atlas = Image.new("RGBA", (max(map(len, POSES.values())) * SIZE[0], len(POSES) * SIZE[1]))
    for row, poses in enumerate(POSES.values()):
        for column, pose in enumerate(poses):
            atlas.paste(character(pose).f.image, (column * SIZE[0], row * SIZE[1]))
    return atlas


def build_frames(name: str) -> str:
    textures, clips = [], []
    for row, (clip, (times, is_loop)) in enumerate(CLIPS.items()):
        frames = []
        for column, time in enumerate(times):
            frames.append('{\n"duration": %s,\n"texture": SubResource("frame_%d")\n}' % (time, len(textures)))
            textures.append(
                '[sub_resource type="AtlasTexture" id="frame_%d"]\natlas = ExtResource("atlas")\nregion = Rect2(%d, %d, %d, %d)\n'
                % (len(textures), column * SIZE[0], row * SIZE[1], *SIZE)
            )
        clips.append(
            '{\n"frames": [%s],\n"loop": %s,\n"name": &"%s",\n"speed": 1.0\n}' % (", ".join(frames), str(is_loop).lower(), clip)
        )
    return (
        '[gd_resource type="SpriteFrames" format=3]\n\n'
        f'[ext_resource type="Texture2D" path="{RES}/{name}.png" id="atlas"]\n\n'
        + "\n".join(textures) + "\n[resource]\nanimations = [" + ", ".join(clips) + "]\n"
    )


def build_scene(name: str) -> str:
    return f"""[gd_scene format=3]

[ext_resource type="SpriteFrames" path="{RES}/{name}.tres" id="frames"]

[node name="{name}" type="AnimatedSprite2D"]
texture_filter = 1
scale = Vector2({SCALE}, {SCALE})
sprite_frames = ExtResource("frames")
animation = &"idle"
centered = false
offset = Vector2({-PIVOT[0]}, {-PIVOT[1]})
"""


def save_preview(atlases: dict[str, Image.Image], path: Path, zoom: int) -> None:
    """Postacie w wierszach, wszystkie klatki obok siebie."""
    count = sum(map(len, POSES.values()))
    sheet = Image.new("RGBA", (count * SIZE[0], len(atlases) * SIZE[1]), (74, 80, 98, 255))
    for y, atlas in enumerate(atlases.values()):
        x = 0
        for row, poses in enumerate(POSES.values()):
            strip = atlas.crop((0, row * SIZE[1], len(poses) * SIZE[0], (row + 1) * SIZE[1]))
            sheet.alpha_composite(strip, (x * SIZE[0], y * SIZE[1]))
            x += len(poses)
    sheet.resize((sheet.width * zoom, sheet.height * zoom), Image.Resampling.NEAREST).save(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", type=Path, help="zapisz też powiększony arkusz do oceny")
    parser.add_argument("--zoom", type=int, default=4)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    EFFECTS.mkdir(parents=True, exist_ok=True)
    atlases = {name: build_atlas(character) for name, character in CHARACTERS.items()}
    for name, atlas in atlases.items():
        atlas.save(OUT / f"{name}.png")
        (OUT / f"{name}.tres").write_text(build_frames(name))
        (OUT / f"{name}.tscn").write_text(build_scene(name))
    for name, art in EFFECT_ART.items():
        build_effect(art).save(EFFECTS / f"{name}.png")
    build_ellipse((20, 8), None).save(EFFECTS / "shadow.png")
    build_ellipse((30, 12), 2).save(EFFECTS / "ring.png")
    if args.preview:
        save_preview(atlases, args.preview, args.zoom)


if __name__ == "__main__":
    main()
