"""Zapis postaci narysowanych w pozach jako atlas PNG, SpriteFrames i scena z pivotem u stóp."""

from pathlib import Path

from PIL import Image

from fighter import POSES
from sprite import grid

UNITS = Path(__file__).resolve().parents[2] / "assets/units"
EFFECTS = UNITS / "effects"
RES = "res://assets/units"
SCALE = 3  # powiększenie na planszy, tylko całkowite
# Czasy klatek w sekundach. Zamach trwa UnitView.WINDUP_TIME, więc cios i wystrzał wypadają w drugiej klatce ataku.
CLIPS = {"idle": ([0.24] * 4, True), "walk": ([0.1] * 4, True), "attack": ([0.12, 0.12, 0.09, 0.1], False)}


def build_effect(text: str, ink: dict[str, str | None]) -> Image.Image:
    """Rysunek ze znaków; kolor z ośmiu cyfr ma własną przezroczystość."""
    art = grid(text)
    image = Image.new("RGBA", (len(art[0]), len(art)))
    for y, line in enumerate(art):
        for x, mark in enumerate(line):
            if ink[mark]:
                image.putpixel((x, y), (tuple(bytes.fromhex(ink[mark])) + (255,))[:4])
    return image


def build_atlas(character) -> Image.Image:
    w, h = character.size
    atlas = Image.new("RGBA", (max(map(len, POSES.values())) * w, len(POSES) * h))
    for row, poses in enumerate(POSES.values()):
        for column, pose in enumerate(poses):
            atlas.paste(character(pose).s.image(), (column * w, row * h))
    return atlas


def build_frames(name: str, folder: str, size: tuple[int, int]) -> str:
    textures, clips = [], []
    for row, (clip, (times, is_loop)) in enumerate(CLIPS.items()):
        frames = []
        for column, time in enumerate(times):
            frames.append('{\n"duration": %s,\n"texture": SubResource("frame_%d")\n}' % (time, len(textures)))
            textures.append(
                '[sub_resource type="AtlasTexture" id="frame_%d"]\natlas = ExtResource("atlas")\nregion = Rect2(%d, %d, %d, %d)\n'
                % (len(textures), column * size[0], row * size[1], *size)
            )
        clips.append(
            '{\n"frames": [%s],\n"loop": %s,\n"name": &"%s",\n"speed": 1.0\n}' % (", ".join(frames), str(is_loop).lower(), clip)
        )
    return (
        '[gd_resource type="SpriteFrames" format=3]\n\n'
        f'[ext_resource type="Texture2D" path="{RES}/{folder}/{name}.png" id="atlas"]\n\n'
        + "\n".join(textures) + "\n[resource]\nanimations = [" + ", ".join(clips) + "]\n"
    )


def build_scene(name: str, folder: str, character) -> str:
    return f"""[gd_scene format=3]

[ext_resource type="Script" path="res://src/ui/battle/unit_sprite.gd" id="script"]
[ext_resource type="SpriteFrames" path="{RES}/{folder}/{name}.tres" id="frames"]
{character.scene_resources}
[node name="{name}" type="AnimatedSprite2D"]
texture_filter = 1
scale = Vector2({SCALE}, {SCALE})
sprite_frames = ExtResource("frames")
animation = &"idle"
centered = false
offset = Vector2({-character.pivot[0]}, {-character.pivot[1]})
script = ExtResource("script")
shadow_size = Vector2i{character.shadow}
hover = {character.hover}
{character.scene_nodes}"""


def save_preview(atlases: dict[str, Image.Image], path: Path, zoom: int) -> None:
    """Postacie w wierszach, wszystkie klatki obok siebie."""
    count, columns = sum(map(len, POSES.values())), max(map(len, POSES.values()))
    sizes = [(atlas.width // columns, atlas.height // len(POSES)) for atlas in atlases.values()]
    sheet = Image.new("RGBA", (count * max(w for w, _ in sizes), sum(h for _, h in sizes)), (74, 80, 98, 255))
    y = 0
    for atlas, (w, h) in zip(atlases.values(), sizes):
        x = 0
        for row, poses in enumerate(POSES.values()):
            sheet.alpha_composite(atlas.crop((0, row * h, len(poses) * w, (row + 1) * h)), (x, y))
            x += len(poses) * w
        y += h
    sheet.resize((sheet.width * zoom, sheet.height * zoom), Image.Resampling.NEAREST).save(path)


def save_characters(characters: dict, folder: str) -> dict[str, Image.Image]:
    """Zapisuje atlas, SpriteFrames i scenę każdej postaci; zwraca atlasy."""
    out = UNITS / folder
    out.mkdir(parents=True, exist_ok=True)
    atlases = {name: build_atlas(character) for name, character in characters.items()}
    for name, atlas in atlases.items():
        atlas.save(out / f"{name}.png")
        (out / f"{name}.tres").write_text(build_frames(name, folder, characters[name].size))
        (out / f"{name}.tscn").write_text(build_scene(name, folder, characters[name]))
    return atlases
