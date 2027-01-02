"""Mroźny Wilk: biały basior z kolcami lodu w grzywie warczy w śnieżycy, para bucha z pyska."""

from frost_parts import flakes, gem, icicles, snow, strokes, tufts, wisp
from pixel_art import Art

RAMPS = {
    "sky": "3c5874 4a6a86 5a7e98 6c92a8 80a6b8 98bac8 b4d0da",
    "pine": "1c3446 284a58 38606a 54808a 86aab4 c4dce4",
    "rock": "20242e 343a48 4c5464 687282",
    "snow": "5a7c9c 86a6c0 b0cadc d2e4ee ecf5fa ffffff",
    "fur": "26344e 52688a 7c94b0 a0b6ca c2d4e0 dfeaf1 f8fcff",
    "shade": "1e2c46 38507a 56709a 7690b0 98b0c8 b8ccdc",
    "ice": "1c5074 2e7ca2 56aac8 86d0e0 b8eef4 ecffff",
    "dark": "080c18 161c2c 2a3348 4c5a74 8496b0",
    "mouth": "200a10 54222c 8a4048 b46464 d48c88",
    "tooth": "4a3418 b08c4c e0c684 fcf0c4",
    "eye": "0a1228 0c64c0 20a8f4 7ce4ff ffffff",
}

EYE_NEAR = """
kkk..........
.kkkkkkk.....
..kkkkkkkkk..
..kkBbyBkkkk.
..kkbyYbBkkkk
...kkbbBkk.kk
....kkkkk...k
"""

EYE_FAR = """
......kkk
..kkkkkk.
.kkBbyBk.
kkkbyYbk.
kk.kbbBk.
k...kkk..
"""

INK = {"k": ("dark", 0), "B": ("eye", 1), "b": ("eye", 2), "y": ("eye", 3), "Y": ("eye", 4)}


def draw(art: Art):
    background(art)
    hind(art)
    mane(art)
    legs(art)
    spikes(art)
    head(art)
    mouth(art)
    for text in ["94 84 3, 104 82 6, 112 86 9, 122 82 8, 126 72 7, 118 66 6, 116 60 3", "104 86 4, 112 92 6, 122 90 5", "118 74 6, 128 68 6, 126 58 4"]:
        wisp(art, text, 2)
    flakes(art, 11, 44, streak=(6, -3), avoid=art.area("44 20!, 108 20!, 110 92!, 44 92!"))


def background(art: Art):
    art.field(0.25 + art.ys / 210 + (art.noise(2, 7, (5, 0.8)) - 0.5) * 0.5, "sky")
    for text in ["0 14 2, 30 20 3, 60 28 1", "20 4 1, 60 8 3, 110 2 1", "96 16 1, 120 10 3, 144 12 1"]:
        wisp(art, text)
    for x, base, h in [(3, 76, 46), (113, 82, 50), (141, 86, 58), (128, 92, 80)]:
        pine(art, x, base, h)
    snow(art, "90 104!, 108 97, 122 92, 144 84!, 144 132!, 0 132!, 0 100!, 40 98, 70 102", bias=0.02, puff=12)
    for outline in ["112 106!, 118 98, 130 97, 133 108, 126 114, 114 113!", "126 108!, 134 102, 142 101, 144 112!, 130 112!", "100 112!, 106 109, 110 111, 106 114!", "120 118!, 128 115, 134 117, 126 120!"]:
        art.shape(outline, "rock", puff=5, bias=0.02)
    snow(art, "114 101!, 118 94, 128 90, 144 86!, 144 102!, 134 101, 130 98, 124 100!, 118 99!", puff=4)
    for line in ["100 122, 116 120, 130 124", "4 112, 14 110, 20 113", "58 116, 70 114, 78 117", "104 128, 122 127", "60 126, 72 125"]:
        art.crease(line, -1)


def pine(art: Art, x: int, base: int, h: int):
    tiers = max(h // 9, 3)
    for i in reversed(range(tiers)):
        top = base - h + i * h / (tiers + 1)
        bottom = top + h / (tiers + 1) * 1.8
        half = 2 + (i + 1) * h / tiers / 5.5
        mask = art.shape(f"{x} {top}!, {x + half * 0.5} {(top + bottom) / 2}, {x + half} {bottom}!, {x + half * 0.3} {bottom - 2}, {x} {bottom}, {x - half * 0.4} {bottom - 2}, {x - half} {bottom - 1}!, {x - half * 0.5} {(top + bottom) / 2}",
                         "pine", puff=4, bias=-0.15, outline=0 if h > 60 else None)
        art.line(f"{x - half * 0.8} {bottom - 2}, {x - half * 0.3} {(top + bottom) / 2}", "pine", 5, mask)
        art.line(f"{x + half * 0.2} {bottom - 3}, {x + half * 0.7} {bottom - 2}", "pine", 4, mask)


def back_lean(x, y):
    return (-1.0, 0.55 + y / 120)


def hind(art: Art):
    art.shape("13 90!, 25 88!, 26 104, 24 110, 30 120, 38 124, 37 128!, 20 128!, 19 114, 13 106", "shade", puff=7, bias=-0.1)
    body = art.shape("-4 38!, 8 34, 20 28, 34 20, 60 18!, 70 90!, 46 102!, 24 98!, 16 86, 10 88, 4 96, -4 108!", "fur", puff=16, bias=0.0, dither=0.12)
    tufts(art, "0 37, 12 32, 24 26, 34 20", "fur", 7, (-1, 0.25), bias=0.14, seed=2)
    art.shift(art.area("-4 62!, 6 66, 14 78, 22 92!, 12 92!, 4 98!, -4 110!") & body, -1)
    strokes(art, body & art.area("-2 36!, 40 20!, 44 98!, -2 100!"), back_lean, 110, 8, 3)


def mane(art: Art):
    chest = art.shape("34 30!, 60 12!, 88 20!, 92 50!, 92 84!, 80 96, 66 102, 48 101, 36 92, 28 70", "fur", puff=14, bias=-0.08, dither=0.12)
    strokes(art, chest, lambda x, y: (-0.7, 1.0), 90, 8, 4)
    art.shift(art.area("50 72!, 92 78!, 86 98!, 50 104!, 40 92!") & chest, -1)
    for line, size, lean, bias, seed in [
        ("38 21, 48 12, 60 11, 74 13, 86 21, 92 28", 8, (-0.35, -1), 0.12, 5),
        ("46 84, 54 92, 64 95, 76 94, 86 88", 10, (-0.1, 1), -0.08, 6),
        ("32 26, 27 38, 30 52, 32 66, 38 80, 46 90", 12, (-1, 0.75), -0.02, 7),
        ("46 22, 40 36, 40 50, 44 66, 52 78", 12, (-1, 0.8), 0.12, 8),
    ]:
        tufts(art, line, "fur", size, lean, bias=bias, seed=seed, width=4)


def legs(art: Art):
    far = art.shape("66 98!, 84 91!, 90 102, 95 109, 96 122, 97 134!, 80 134!, 82 120, 82 112, 74 107", "fur", puff=8, bias=0.02)
    art.shift(art.area("64 96!, 82 92!, 84 108!, 78 110!") & far, -2)
    tufts(art, "64 97, 72 100, 80 98", "shade", 8, (0.1, 1), seed=9, width=4)
    near = art.shape("22 93!, 32 84!, 44 88, 48 102, 52 114, 60 134!, 39 134!, 37 122, 30 110, 24 102", "fur", puff=10, bias=0.1)
    strokes(art, near, lambda x, y: (0.35, 1.0), 26, 8, 12)
    tufts(art, "32 82, 24 90, 24 98", "fur", 8, (-0.9, 0.5), bias=0.06, seed=10, width=4)
    for line in ["46 128, 47 134", "52 126, 54 134", "86 126, 86 134", "91 126, 92 134"]:
        art.line(line, "fur", 1)
    for x, y in [(81, 121), (82, 128)]:
        art.shape(f"{x + 3} {y - 2}!, {x + 4} {y + 1}!, {x - 2} {y + 2}!", "ice", flat=4)


def spikes(art: Art):
    for outline, center, bias in [
        ("37 1, 46 7, 54 17, 50 22, 42 21", "46 14", 0.12), ("57 0, 62 5, 67 17, 62 20, 59 13", "62 12", 0.12), ("76 5, 79 10, 81 21, 75 20", "78 15", 0.1),
        ("88 14, 89 23, 84 22", "87 20", 0.1), ("23 15, 34 20, 44 30, 38 34, 32 30", "35 25", 0.12), ("24 35, 34 34, 42 37, 42 43, 33 42", "35 38", 0.12),
        ("24 58, 32 50, 41 47, 42 55, 36 58", "36 53", 0.1), ("34 82, 38 71, 45 67, 48 74, 42 78", "42 73", 0.08),
    ]:
        gem(art, outline, center, "ice", bias, contrast=0.36)
    icicles(art, "52 88 9 3, 59 94 9 3, 62 92 20 5, 66 95 8 3, 71 93 7 3")


def head(art: Art):
    for outline, inner in [
        ("52 44!, 52 26, 57 18!, 64 22, 73 32!, 64 40", "55 40!, 56 27, 58 23!, 63 28, 67 34!, 61 38"),
        ("89 29!, 98 24, 104 18!, 107 26, 105 44!, 96 38", "97 32!, 103 24!, 104 30, 103 40!, 99 36"),
    ]:
        art.shape(outline, "fur", puff=4, bias=0.08)
        hollow = art.shape(inner, "shade", puff=3, bias=-0.22, outline=None)
        tufts(art, "60 38, 64 36" if outline.startswith("52") else "99 37, 103 39", "fur", 9, (-0.2, -1), bias=-0.05, seed=3, width=3, every=3, outline=None)
    # Cień głowy na grzywie odcina policzki od karku
    fur = art.ramp == art.names.index("fur")
    art.shift(art.area("56 34!, 40 40, 30 54, 32 72, 46 84, 62 88!, 62 40!") & fur, -1)
    art.shift(art.area("56 38!, 45 44, 36 56, 38 70, 48 80, 62 84!, 62 40!") & fur, -1)
    skull = art.shape("52 44, 60 34, 74 27, 86 25, 96 28, 103 38, 107 48, 110 58, 108 68, 98 76, 84 80, 66 78, 52 72, 46 60", "fur", puff=13, bias=0.12, light=(-0.4, -0.85), dither=0.1)
    strokes(art, skull & art.area("44 42!, 72 54!, 74 78!, 44 78!"), lambda x, y: (-1.0, 0.45), 46, 8, 13)
    strokes(art, skull & art.area("60 28!, 100 28!, 104 46!, 64 46!"), lambda x, y: ((x - 86) / 20, -1.0), 40, 6, 14)
    # Policzki z dłuższego włosa
    tufts(art, "58 40, 50 48, 50 60, 54 70, 62 76", "fur", 12, (-1, 0.55), bias=0.16, seed=15, width=6)
    tufts(art, "66 34, 74 31, 84 29, 94 32", "fur", 6, (-0.1, -1), bias=0.14, seed=17, width=5)
    tufts(art, "105 44, 108 54, 108 62, 103 69", "fur", 6, (0.8, 0.7), bias=0.05, seed=16, width=3)
    # Włos z czoła przechodzi w grzywę bez konturu
    crown = art.area("62 26!, 99 26!, 99 36!, 62 36!") & (art.ramp == art.names.index("fur")) & (art.level == 0)
    art.put(crown, "fur", 4)
    # Ciemna pręga na czole i cienie pod brwiami
    for outline in ["82 28, 88 26, 90 36, 90 48, 92 56, 86 58, 82 48, 80 38", "66 50!, 74 49, 82 54, 86 60, 78 61, 72 59", "93 58!, 94 51, 102 49, 101 57"]:
        art.shift(art.area(outline) & skull, -1)
    art.shift(art.area("84 34, 88 32, 90 44, 90 54, 86 55, 84 46") & skull, -1)
    for outline in ["73 48!, 77 44, 82 45, 84 51, 81 53!, 77 50", "91 50!, 93 45, 97 44, 99 48!, 95 50"]:
        art.shape(outline, "fur", flat=6, outline=None)
    art.stamp(EYE_NEAR, 69, 49, INK)
    art.stamp(EYE_FAR, 92, 49, INK)
    # Kufa: zmarszczki gniewu i nos
    muzzle = art.shape("74 64!, 80 59, 88 57, 95 58, 99 64, 99 72, 95 76, 84 76, 77 71", "fur", puff=7, bias=0.16, outline=None)
    for line in ["80 60, 84 58, 90 59", "79 62, 85 61, 88 63", "93 58, 96 60, 97 63", "76 65, 82 66, 85 69"]:
        art.crease(line, -2, muzzle)
    nose = art.shape("86 66!, 90 64, 96 64, 99 66!, 97 71, 93 74, 89 72", "dark", puff=4, bias=-0.1)
    art.line("89 66, 95 66", "dark", 4, nose)
    art.dots("90 70, 96 70, 91 70, 95 70", "dark", 0)
    for line in ["99 68, 106 66", "99 70, 107 72"]:
        art.line(line, "fur", 6)


def mouth(art: Art):
    art.shape("70 68!, 76 67, 82 73, 98 75!, 97 82, 93 94!, 87 97, 80 94, 75 85, 71 76", "dark", puff=4, bias=-0.3)
    art.shape("76 73!, 83 77, 95 77!, 92 91!, 83 92!, 78 83", "mouth", puff=5, bias=-0.3, outline=None)
    art.shape("82 84, 87 82, 91 85, 90 92!, 83 92!", "mouth", puff=3, bias=0.22, outline=1)
    art.line("87 85, 87 91", "mouth", 2)
    for x, y, h, w in [(83, 75, 8, 4), (86.5, 76, 3, 2), (89.5, 76, 3, 2), (94, 76, 7, 3.5), (82, 93, -7, 4), (85.5, 93, -3, 2), (88.5, 93, -3, 2), (92, 92, -7, 3.5)]:
        mask = art.shape(f"{x - w / 2} {y}!, {x + w / 2} {y}!, {x} {y + h}!", "tooth", flat=2)
        art.line(f"{x - w * 0.2} {y}, {x} {y + h * 0.7}", "tooth", 3, mask)
    art.dots("73 71, 75 73, 76 76, 77 79, 78 82", "mouth", 3)
    icicles(art, "56 71 11 4, 53 71 6 2, 59 70 6 2, 104 69 11 3, 79 93 8 3, 83 97 12 3, 90 97 6 3, 87 98 4 2")
