"""Twardy Sukub: atletka w poszarpanej koszuli, z owiniętymi pięściami, na tle areny."""

from pixel_art import Art
from portrait_parts import horn, lantern, lock, plank, wing

RAMPS = {
    "wall": "16130f 211d17 2f2a20 3f3828 554b33 73643f 957f48",
    "floor": "1d1711 2c241a 3d3224 514230 67543b",
    "wood": "1c100b 351e12 50301b 6c4326 875a35",
    "light": "7a4a12 b87a1e e0a52e f8cf55 fff0a0 fffbe0",
    "metal": "120f0e 28231f 463e36 6b5f50 948774",
    "crowd": "0f0d0b 191511 221d17",
    "skin": "36101a 6a2028 933440 b54a4a cd6455 e28268 f5ab86",
    "hair": "0d090d 1a1218 2a1e26 3f2e36 5c4549",
    "horn": "160e0f 33201f 523634 75524a 9a7864 c9ae8c ead8b4",
    "wing": "1c0d12 3f1c22 5f2d30 7d423e 98584c",
    "bone": "120b10 2a1a21 422b32 5f4145",
    "shirt": "0e0b0d 1d181b 2c2528 3d3536 514848",
    "leather": "170c08 38200f 57341a 774b27 966739",
    "wrap": "2c2218 6a5840 948059 b9a57a d8c89c",
    "steel": "17181c 4c515a 7f8791 b6bec6 eef2f4",
    "eye": "0d070a 7a4a06 d89a10 ffd83c fff3a0 f4ece0 c4b0a4",
}

EYE_FAR = """
kk........
.kkkkkkk..
.kkkkkkkkk
..kwohowkk
..kwwyhwk.
...kwwww..
....ssss..
"""

EYE_NEAR = """
...........kk
.....kkkkkkk.
...kkkkkkkk..
.kkkwoohowwk.
kkwwwhyyhwk..
.kwwwhyhww...
..sswwwws....
....ssss.....
"""

INK = {"k": ("eye", 0), "o": ("eye", 2), "h": ("eye", 3), "y": ("eye", 4), "w": ("eye", 5), "W": ("eye", 6), "s": ("skin", 2)}


def draw(art: Art):
    background(art)
    wing(art, "33 40!, 24 46, 14 54, 7 62, 3 78, 0 98!, 6 92, 10 90, 13 94, 16 99!, 20 90, 26 87, 33 90!, 42 78, 58 72!, 46 62, 38 52", [
        "58 72 6, 47 67 5, 39 56 4, 33 40 5", "33 40 4, 20 49 3.5, 8 61 3, 3 80 2.5, 0 104 1.5", "32 42 3, 21 58 2.5, 17 78 2, 16 99 1",
        "33 42 3, 29 60 2, 31 76 1.5, 33 90 1"], "33 40 4, 34 36 3, 38 33 1", ["12 66, 11 78, 8 88", "24 60, 24 74, 22 86"])
    wing(art, "114 38!, 122 45, 131 53, 138 62, 142 80, 144 104!, 140 95, 135 91, 132 96, 130 103!, 126 92, 122 90, 118 92!, 110 80, 94 74!, 102 64, 109 52", [
        "92 72 6, 101 66 5, 109 55 4, 114 38 5", "114 38 4, 126 48 3.5, 136 59 3, 141 78 2.5, 144 112 1.5", "115 41 3, 124 58 2.5, 129 78 2, 130 103 1",
        "114 41 3, 118 60 2, 119 76 1.5, 118 92 1"], "114 38 4, 112 34 3, 108 32 1", ["133 66, 135 78, 136 88", "121 62, 124 76, 125 86"])
    # Dziury w błonach
    for tear in ["8 83!, 11 81!, 10 87!", "137 84!, 140 88!, 138 92!", "126 80!, 128 81!, 127 84!"]:
        art.put(art.area(tear), "wall", 1)

    # Tył włosów
    art.shape("56 20, 48 28, 48 44, 52 60, 56 70, 90 72, 98 58, 97 38, 90 22, 76 14", "hair", puff=10, bias=-0.15)
    for path in ["90 24 6, 95 20 3, 97 17 1", "92 34 6, 98 36 4, 101 42 1", "92 46 6, 97 52 4, 101 53 1", "92 56 7, 97 64 5, 102 66 1",
                 "50 40 5, 45 41 3, 40 40 1", "50 46 5, 46 52 3, 42 51 1", "51 54 5, 49 62 3, 52 68 1"]:
        lock(art, path)
    body(art)
    face(art)
    hair_front(art)
    fists(art)


def background(art: Art):
    light = art.glow(26, 26, 62, 52)
    art.field(0.16 + light * 0.72 + (art.noise(5, 5) - 0.5) * 0.14, "wall")
    # Cegły w nieregularnych rzędach
    for row, y in enumerate(range(6, 62, 8)):
        art.crease(f"0 {y}, 70 {y + 1}, 143 {y}", -2)
        for x in range(4 + (row % 2) * 7, 144, 14):
            art.crease(f"{x + (row * 5) % 3} {y}, {x} {y + 7}", -1)
    # Widownia za barierką
    for x, y, r in [(4, 58, 6), (16, 60, 5), (108, 60, 5), (120, 57, 6), (134, 59, 6), (143, 56, 5), (30, 61, 5)]:
        art.shape(f"{x - r} {y}, {x} {y - r - 2}, {x + r} {y}, {x + r + 4} {y + 14}!, {x - r - 4} {y + 14}!", "crowd", puff=5)
    art.field(0.45 + art.glow(26, 110, 80, 40) * 0.4 - (art.ys < 104) * 0.25, "floor", art.ys >= 100)
    art.put((art.ys >= 66) & (art.ys < 100), "wall", 1)
    for y in (64, 84):
        plank(art, f"0 {y}!, 144 {y - 1}!, 144 {y + 5}!, 0 {y + 5}!", f"0 {y + 1}, 144 {y}", f"0 {y + 4}, 144 {y + 4}", 2, bias=-0.2)
    for joint in ["0 108, 60 106, 143 109", "0 120, 70 118, 143 121", "20 100, 12 108", "120 100, 130 109, 136 120", "8 120, 0 131"]:
        art.crease(joint, -1)
    plank(art, "0 8!, 7 8!, 7 64!, 0 64!", "1 8, 1 64", "6 8, 6 64", 3, bias=-0.05)
    plank(art, "124 8!, 131 8!, 131 64!, 124 64!", "125 8, 125 64", "130 8, 130 64", 3, bias=-0.15)
    plank(art, "7 24!, 26 6!, 32 6!, 7 32!", "7 26, 28 7", "7 31, 32 7", 3)
    plank(art, "124 24!, 108 6!, 102 6!, 124 31!", "124 26, 107 7", "124 30, 103 7", 3, bias=-0.1)
    plank(art, "0 0!, 144 0!, 144 5!, 72 8!, 0 6!", "0 1, 144 0", "0 5, 144 4", 4, bias=-0.05)
    lantern(art, 26, 21)
    for y in range(6, 14, 2):
        art.dots(f"{26 + y // 2 % 2} {y}", "metal", 3)


def body(art: Art):
    # Dalsze ramię (z lewej), schowane za uniesionym przedramieniem
    art.shape("50 74, 44 82, 36 92, 26 104, 30 122, 44 114, 54 96, 58 76", "skin", puff=9, bias=-0.1)
    neck = art.shape("62 58!, 62 72, 52 77, 56 92, 88 92, 92 78, 82 72, 82 52!", "skin", puff=12, bias=-0.05)
    art.shift(art.area("60 60!, 70 69, 84 58!, 84 68, 72 74, 62 71") & neck, -1)
    art.line("58 81, 65 80, 70 83", "skin", 2, neck)
    art.line("84 79, 78 80, 73 83", "skin", 2, neck)
    # Bliższe ramię: bark i biceps
    arm = art.shape("92 80, 98 74, 107 75, 114 82, 117 92, 121 102, 127 116, 130 132!, 104 132!, 104 116, 96 104, 91 92", "skin", puff=12)
    art.shift(art.area("96 100, 106 97, 116 100, 110 104, 102 106") & arm, -1)
    art.crease("113 84, 116 94, 113 98, 105 97", -1, arm)
    art.shift(art.area("97 84, 103 80, 107 84, 103 91, 97 92") & arm, 1)
    art.shift(art.area("107 106, 113 103, 118 109, 114 114, 108 112") & arm, 1)
    shirt = art.shape("54 82!, 60 85, 72 87, 84 86, 89 78!, 94 88, 97 104, 98 118, 95 132!, 50 132!, 47 118, 44 104, 48 90", "shirt", puff=14, bias=-0.02)
    for fold in ["52 96, 58 104, 60 116", "88 94, 84 106, 86 118", "66 92, 70 100", "50 118, 62 122, 78 120, 94 124", "56 126, 70 129"]:
        art.crease(fold, -1, shirt)
    art.crease("62 90, 72 93, 82 91", 1, shirt)
    art.shape("70 126!, 80 124!, 76 129!", "skin", flat=3, clip=shirt)
    # Skórzane pasy
    for path, inner in [("56 70 6, 56 84 6, 57 98 6, 64 112 6, 78 124 6, 90 131 6", True), ("88 72 7, 92 80 7, 92 86 5", True),
                        ("60 90 4, 74 85 4, 88 79 4", True), ("48 122 6, 62 119 6, 70 117 5", True)]:
        belt = art.tube(path, "leather", puff=2.5, bias=0.02)
        art.crease(", ".join(" ".join(p.split()[:2]) for p in path.split(",")), 1, belt)
    for x, y in [(56, 82), (59, 99), (55, 121)]:
        art.stamp("sSSSSs\nS....m\nS.nn.m\nS....m\nmmmmmk", x - 3, y - 2, {
            "s": ("steel", 2), "S": ("steel", 3), "m": ("steel", 1), "k": ("steel", 0), "n": ("leather", 0)})
    art.stamp(".sSs.\nS...m\nS...m\n.mmm.", 88, 83, {"s": ("steel", 3), "S": ("steel", 4), "m": ("steel", 2)})
    # Blizny
    for scar in ["108 80, 104 87", "111 84, 106 85, 101 89", "118 104, 109 107", "105 108, 100 113", "122 116, 116 120", "76 78, 80 76"]:
        art.line(scar, "skin", 1, arm | neck)
    # Obroża z kolcami
    collar = art.tube("61 66 5, 70 71 6, 80 68 6, 84 62 5", "shirt", puff=3)
    for x, y, tip in [(65, 71, 5), (71, 73, 5), (77, 72, 5), (82, 68, 4)]:
        art.shape(f"{x - 2} {y}!, {x + 2} {y - 1}!, {x} {y + tip}!", "steel", puff=2, bias=0.15)


def face(art: Art):
    skin = art.shape("55 42, 55 49, 57 56, 60 61, 65 66, 69 67.5, 74 65, 80 60, 83 53, 85 44, 84 34, 76 28, 64 28, 57 33", "skin", flat=4)
    art.shift(art.area("80 34!, 84 32!, 87 50!, 83 57, 76 65, 70 69!, 76 60, 81 52, 82 44") & skin, -1)
    art.shift(art.area("54 38!, 58 30!, 76 27!, 84 36!, 78 34, 66 33, 60 36, 57 44, 55 48!") & skin, -1)
    art.shift(art.area("60 37, 68 37, 68 43, 63 43") & skin, 1)
    art.shift(art.area("72 51, 80 48, 80 54, 74 56") & skin, 1)
    art.shift(art.area("57 50, 61 51, 61 55, 59 57") & skin, 1)
    # Brwi ściągnięte ku nosowi; prawą przecina blizna
    for brow in ["55 40, 58 41, 63 45", "55 41, 58 42, 62 45", "67 44, 71 42, 74 40", "67 43, 71 41, 74 39", "77 39, 81 40", "77 38, 80 39"]:
        art.line(brow, "hair", 0)
    art.line("74 35, 75 38, 76 41", "skin", 6)
    art.stamp(EYE_FAR, 54, 43, INK)
    art.stamp(EYE_NEAR, 68, 41, INK)
    # Nos z zadrapaniem
    art.line("65 48, 64 51, 63 54", "skin", 3)
    art.line("64 55, 66 56, 68 55", "skin", 1)
    art.line("66 49, 66 53", "skin", 5)
    art.dots("65 53, 66 53", "skin", 6)
    for scar in ["57 53, 59 51", "77 52, 80 54", "77 54, 80 51"]:
        art.line(scar, "skin", 2, skin)
    # Szeroki uśmiech z kłem
    art.shape("61 58!, 66 59, 71 57.5, 76 55!, 74.5 59, 70 62, 65 62", "eye", flat=5)
    art.line("64 61, 67 62, 70 61, 73 59", "eye", 6)
    art.dots("71 58, 72 59, 73 58", "eye", 0)
    art.line("66 64, 69 64", "skin", 2)
    art.dots("60 57, 77 54, 78 53", "skin", 1)
    ear = art.shape("83 42!, 87 39, 93 35!, 91 42, 88 48, 85 51!", "skin", puff=4, bias=-0.05)
    art.crease("90 39, 87 43, 86 48", -2, ear)
    for x, y in [(91, 43), (88, 48), (86, 50)]:
        art.dots(f"{x} {y}, {x} {y + 1}", "steel", 4)
        art.dots(f"{x + 1} {y + 1}, {x - 1} {y + 1}", "steel", 2)


def hair_front(art: Art):
    top = art.shape("56 32!, 60 22, 68 16, 78 15, 88 22, 92 34, 90 40!, 86 38, 84 46!, 82 38, 80 32, 74 30, 68 31, 62 31", "hair", puff=7, bias=-0.05)
    art.strands("70 16, 78 22, 84 40", "82 16, 88 26, 90 38", 5, [1, -1], top)
    art.strands("66 18, 60 24, 57 32", "76 16, 70 22, 66 30", 4, [1, -1, 1], top)
    for path in ["72 18 8, 62 24 8, 56 34 7, 54 44 4, 52 50 1", "70 22 6, 62 28 6, 59 36 4, 61 42 1", "72 24 6, 68 30 5, 69 36 3, 68 40 1",
                 "66 18 6, 57 24 7, 52 34 6, 50 44 4, 46 47 1", "78 16 5, 70 12 4, 64 13 1", "84 18 5, 82 12 3, 86 9 1", "76 17 6, 68 15 4, 61 18 1"]:
        lock(art, path, bias=0.0)
    # Warkocz na ramieniu
    path = "89 52 6, 88 62 6, 86 72 6, 84 82 5, 83 92 2"
    braid = art.tube(path, "hair", puff=2.6, bias=0.05)
    art.bands(path, 3.4, -2, braid, 0.6)
    horn(art, "50 32 11, 46 26 10, 45 18 6, 48 11 3, 51 7 1", bias=-0.12)
    horn(art, "75 30 12, 77 22 9, 79 15 6.5", bias=-0.12)
    # Ułamany i spiczasty czubek
    art.shape("76 17!, 78 15!, 79 17!, 82 14!, 80 8, 75 2!, 75 9", "horn", puff=3, bias=0.35)


def fists(art: Art):
    # Lewa pięść w górze
    forearm = "24 116 17, 26 106 14, 31 92 11, 35 84 10"
    art.shape("16 104, 14 114, 18 126, 25 129, 36 122, 34 104", "skin", puff=9)
    wrap = art.tube("25 105 14, 30 92 12, 35 82 10", "wrap", puff=6)
    art.bands("24 109 15, 30 92 12, 36 80 10", 3.2, -1, wrap)
    fist(art, 32, 66)
    # Prawa pięść przed tułowiem
    art.shape("112 108, 124 112, 131 124, 131 132!, 104 132!, 106 122", "skin", puff=10)
    path = "114 122 15, 104 116 14, 94 110 12"
    wrap = art.tube(path, "wrap", puff=6)
    art.bands(path, 3.2, -1, wrap)
    fist(art, 73, 98, True)
    art.line("118 113, 125 116", "skin", 1)


def fist(art: Art, x: int, y: int, facing_left=False):
    """Pięść w rękawicy bez palców, z ćwiekami na nadgarstku."""

    def at(text: str) -> str:
        points = []
        for chunk in text.split(","):
            sharp = "!" if chunk.strip().endswith("!") else ""
            values = chunk.strip().rstrip("!").split()
            px = 20 - float(values[0]) if facing_left else float(values[0])
            points.append(" ".join([str(x + px), str(y + float(values[1])), *values[2:]]) + sharp)
        return ", ".join(points)

    art.shape(at("1 4, 6 1, 13 3, 15 10, 13 18, 6 20, 1 17"), "leather", puff=6, bias=-0.08)
    for path in ["9 4 5, 15 4 5.5, 17 5 5", "9 9 5, 15 9 5.5, 18 10 5", "9 14 5, 14 14 5.5, 17 15 5", "8 18 4, 12 19 4.5, 14 19 4"]:
        art.tube(at(path), "skin", puff=2.5, bias=0.05)
    glove = art.shape(at("2 3!, 7 1, 11 2!, 10 8, 11 13, 9 20!, 3 19!, 1 11"), "leather", puff=5, bias=-0.05)
    for seam in ["10 7, 5 8", "11 12, 5 12", "10 16, 5 16"]:
        art.crease(at(seam), -1, glove)
    band = art.tube(at("1 2 4, -1 10 4, 1 19 4"), "leather", puff=2, bias=0.12)
    for spike in ["0 2!, 1 5!, -4 1!", "-1 7!, -1 10!, -5 8!", "-1 13!, 0 16!, -5 15!"]:
        art.shape(at(spike), "steel", puff=2, bias=0.15)
