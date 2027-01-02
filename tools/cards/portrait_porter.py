"""Tragarz Zombie: zgarbiony trup w czapce bagażowego, przygnieciony górą skrzyń i kufrów."""

from frost_parts import wisp
from pixel_art import Art
from portrait_parts import lantern

RAMPS = {
    "wall": "0c1014 161c20 222a2c 30393a 424c4a",
    "skin": "10180e 26341e 42542e 627644 849a5e a8ba7e ccd8a4",
    "flesh": "28080c 58141c 8c2c30 b85048 d88470",
    "wood": "1a0e08 3a2212 5e3a1c 84562a a8763c c89a58 e4c080",
    "crate": "140c0a 2e2018 4c3826 6c5238 8c7050 ac9070",
    "trunk": "14080c 34141c 5a2430 803c44 a45c5c",
    "iron": "0c1014 222a32 424e58 6c7a84 9cacb4 d0dce0",
    "gold": "2c1808 64400e a07018 d8a62c f8d860 fff8c0",
    "coat": "10080c 341018 601c26 8c2c34 b04a48 cc7462",
    "rope": "2a1c0c 6a5028 a08448 ccb070 ecd8a0",
    "bone": "2c2c1c 8c8c68 c8c49c ece8c8 fffff0",
    "eye": "0c0c08 6a6a30 c8c850 f4f4a0 ffffff",
    "hair": "0a0c0a 1c201c 30362e 48503e",
    "metal": "0c0c10 2a2e36 565e6a 8c96a0",
    "light": "6a3a10 c07820 f0b040 ffe080 fffbd8",
}


def box(art: Art, x, y, w, h, ramp="wood", planks=3, lean=0.0, bias=0.0):
    """Skrzynia z desek w ramie; lean przesuwa górną krawędź."""
    outline = f"{x + lean} {y}!, {x + w + lean} {y}!, {x + w} {y + h}!, {x} {y + h}!"
    mask = art.shape(outline, ramp, puff=5, bias=bias)
    for i in range(1, planks):
        ly = y + h * i / planks
        shift = lean * (1 - i / planks)
        art.crease(f"{x + shift} {ly}, {x + w + shift} {ly}", -2, mask)
        art.crease(f"{x + shift} {ly + 1}, {x + w + shift} {ly + 1}", 1, mask)
    for k in range(4):
        gx, gy = x + 8 + (k * 17) % max(w - 20, 1), y + 5 + (k * 11) % max(h - 8, 1)
        art.crease(f"{gx} {gy}, {gx + 9} {gy}", -1, mask)
    for side in (0, 1):
        sx = x + side * (w - 5)
        art.shape(f"{sx + lean} {y}!, {sx + 5 + lean} {y}!, {sx + 5} {y + h}!, {sx} {y + h}!", ramp, puff=2, bias=bias + 0.1, outline=1)
        art.dots(f"{sx + 2 + lean} {y + 3}, {sx + 2} {y + h - 4}", "iron", 4)


def draw(art: Art):
    background(art)
    load(art)
    body(art)
    head(art)
    cap(art)
    straps(art)
    hands(art)


def background(art: Art):
    art.field(0.25 + art.glow(18, 30, 60, 60) * 0.55 + (art.noise(5, 5) - 0.5) * 0.2, "wall")
    for row, y in enumerate(range(0, 132, 12)):
        art.line(f"0 {y}, 144 {y}", "wall", 0)
        for x in range(-6 + (row % 2) * 11, 144, 22):
            art.line(f"{x} {y}, {x} {y + 11}", "wall", 0)
            art.crease(f"{x + 2} {y + 1}, {x + 18} {y + 1}", 1)
    lantern(art, 16, 20, 11)
    for radius in (30, 20):
        art.shift((art.glow(16, 26, radius) > art.dither * 0.7) & (art.ramp == 0), 1)


def load(art: Art):
    """Góra bagażu wyższa niż sam tragarz."""
    box(art, 52, -14, 48, 28, "crate", 3, 3, -0.06)
    box(art, 98, 8, 44, 32, "wood", 3, -2, -0.08)
    # Okuty kufer
    trunk = art.shape("38 20!, 42 12, 58 9, 86 9, 96 13, 99 21!, 99 42!, 38 42!", "trunk", puff=8, bias=0.02)
    art.line("38 23, 99 23", "trunk", 0, trunk)
    for x in (44, 88):
        art.shape(f"{x} 10!, {x + 6} 9!, {x + 6} 42!, {x} 42!", "gold", puff=3, bias=-0.1)
        art.dots(f"{x + 3} 15, {x + 3} 27, {x + 3} 37", "gold", 5)
    art.shape("63 19!, 73 19!, 73 30!, 68 33!, 63 30!", "gold", puff=3, bias=0.12)
    art.dots("68 24, 68 25, 68 26, 67 24", "gold", 0)
    box(art, 88, 40, 50, 40, "wood", 4, 2, 0.02)
    art.line("96 46, 130 74", "wood", 1)
    art.shape("93 42!, 98 42!, 134 78!, 128 78!", "wood", puff=2, bias=0.1, outline=1)
    # Znak „góra” i „kruche”
    art.line("114 50, 110 54", "trunk", 1)
    art.line("114 50, 118 54", "trunk", 1)
    art.line("114 50, 114 60", "trunk", 1)
    box(art, 100, 79, 42, 34, "crate", 3, 0, -0.04)
    # Zwisający but i zwój materiału
    roll = art.tube("2 44 13, 22 40 14, 40 43 14", "coat", puff=6, bias=0.08)
    art.bands("2 44 13, 22 40 14, 40 43 14", 9, -1, roll)
    art.tube("4 44 8, 4.1 44 8", "coat", puff=3, bias=-0.1)
    art.tube("4 44 3, 4.1 44 3", "coat", flat=1, outline=None)


def body(art: Art):
    hump = art.shape("10 134!, 12 112, 22 92, 38 74, 60 62, 84 64, 102 78, 112 98, 118 134!", "coat", puff=17, bias=0.0)
    for line in ["24 98, 20 114, 24 132", "96 82, 104 102, 102 130", "72 104, 78 118, 76 132", "42 104, 36 118, 40 132"]:
        art.crease(line, -1, hump)
    # Dziury w liberii i gwoździe zamiast guzików
    for outline in ["86 92, 95 90, 97 100, 89 103", "18 116, 27 112, 29 121, 21 124"]:
        art.shape(outline, "skin", puff=4, bias=-0.1, outline=0)
    for x, y in [(56, 112), (55, 122)]:
        art.tube(f"{x} {y} 4, {x} {y} 4", "gold", puff=2, bias=0.05)
        art.tube(f"{x + 13} {y} 4, {x + 13} {y} 4", "gold", puff=2, bias=-0.05)
    art.line("62 104, 61 132", "gold", 2, hump)
    # Epolet
    mask = art.shape("18 96!, 28 84, 40 80!, 42 87, 30 92, 23 102!", "gold", puff=3, bias=-0.05)
    art.shift(mask & ((art.xs + art.ys) % 3 == 0), -1)


def head(art: Art):
    """Głowa wysunięta do przodu pod ciężarem; żuchwa wisi krzywo."""
    art.shape("42 88!, 46 98, 54 107, 66 108, 75 101, 79 88!", "skin", puff=8, bias=-0.06)
    art.shape("45 86!, 60 84, 77 86!, 73 97, 64 102, 53 100, 47 94", "flesh", puff=8, bias=-0.3, outline=0)
    art.shape("55 99, 60 94, 69 95, 70 101, 63 104", "flesh", puff=4, bias=0.12, outline=None)
    for x, y, h in [(50, 97, 5), (57, 101, 4), (70, 98, 5)]:
        art.shape(f"{x - 2} {y + 1}!, {x + 2} {y + 1}!, {x + 1} {y - h}!, {x - 1} {y - h}!", "bone", puff=2, bias=0.05)
    skin = art.shape("34 60, 36 46, 46 38, 62 36, 76 40, 84 52, 84 66, 80 78, 78 88!, 68 86, 56 86, 44 88!, 40 78, 35 70", "skin", puff=13, bias=0.06)
    for outline in ["39 58, 48 55, 56 59, 55 69, 46 71, 39 67", "63 58, 72 54, 81 58, 81 67, 73 71, 64 67"]:
        art.shift(art.area(outline) & skin, -2)
    for outline in ["38 72, 47 73, 49 80, 42 82", "70 73, 80 71, 79 80, 72 81", "50 42, 66 41, 64 47, 52 48"]:
        art.shift(art.area(outline) & skin, 1)
    for line in ["40 74, 44 80, 50 83", "78 74, 74 80, 69 83", "44 50, 52 48, 58 50", "64 49, 72 47, 79 50"]:
        art.crease(line, -1, skin)
    # Wytrzeszczone oko i zapadły oczodół
    art.tube("47 63 12, 47.1 63 12", "eye", puff=5, bias=0.3)
    art.tube("49 64 4.2, 49.1 64 4.2", "eye", flat=0, outline=None)
    art.dots("48 62", "eye", 4)
    for line in ["42 60, 45 62", "43 67, 46 65", "51 58, 49 60"]:
        art.line(line, "flesh", 3)
    art.tube("72 62 9, 72.1 62 9", "flesh", flat=0, outline=0)
    art.dots("71 63, 72 63, 72 62, 71 62", "eye", 3)
    art.line("40 56, 47 55, 54 58", "skin", 0)
    art.line("65 57, 72 54, 80 57", "skin", 0)
    # Nos: same nozdrza i chrząstka
    art.shape("56 66!, 62 66!, 65 76, 62 79, 55 79, 53 76", "skin", puff=5, bias=0.14)
    art.shape("55 76!, 58 74!, 58 79!, 55 79!", "flesh", flat=0, outline=None)
    art.shape("60 74!, 63 76!, 62 79!, 60 79!", "flesh", flat=0, outline=None)
    for i, x in enumerate((49, 54, 59, 64, 69, 74)):
        if i not in (1, 4):
            art.shape(f"{x - 2} 85!, {x + 2} 85!, {x + 1} 90!, {x - 1} 90!", "bone", puff=2, bias=0.02)
    # Szwy na policzku i dziura do kości
    seam = "75 44, 78 54, 84 60"
    art.line(seam, "flesh", 1)
    for x, y in [(74, 46), (76, 50), (78, 54), (81, 58)]:
        art.line(f"{x - 2} {y + 1}, {x + 3} {y - 1}", "bone", 3)
    art.shape("37 74, 43 74, 45 80, 40 83", "flesh", puff=3, bias=-0.05)
    art.line("39 77, 43 77", "bone", 3)
    art.line("40 80, 43 80", "bone", 2)
    # Uszy
    near = art.shape("34 58, 28 54, 26 62, 29 71, 35 72", "skin", puff=4, bias=0.02)
    art.crease("32 60, 30 65, 33 69", -2, near)
    art.shape("84 56, 90 55, 91 64, 87 70, 84 70", "skin", puff=4, bias=-0.12)
    for path in ["37 50 2, 32 54 2, 33 60 1", "81 48 2, 87 52 2, 86 58 1", "44 41 2, 40 48 1.4", "70 39 2, 74 46 1.4"]:
        art.tube(path, "hair", puff=1.5)


def cap(art: Art):
    """Okrągła czapka bagażowego na bakier."""
    top = art.shape("42 36!, 45 22!, 74 19!, 79 33!, 62 40", "coat", puff=7, bias=0.1)
    art.shape("45 22!, 52 18, 66 16, 74 19!, 64 23, 54 24", "coat", puff=3, bias=0.22)
    art.crease("50 24, 48 36", 1, top)
    band = art.shape("41 33!, 60 36, 79 29!, 80 35!, 61 42, 42 39!", "gold", puff=3, bias=0.04)
    art.put(band & ((art.xs * 2 + art.ys) % 7 == 0), "gold", 1)
    art.tube("60 30 6, 60.1 30 6", "gold", puff=3, bias=0.14)
    art.dots("60 30, 59 30, 61 30, 60 29, 60 31", "coat", 2)
    art.line("46 39, 48 50, 54 57", "trunk", 1)


def straps(art: Art):
    """Liny, które trzymają ładunek, wrzynają się w ramiona."""
    for path in ["30 84 5, 34 98 5, 30 116 5, 32 136 5", "98 76 5, 92 90 5, 97 112 5, 94 136 5", "52 -4 4, 50 10 4, 48 26 4", "138 14 4, 120 26 4, 100 44 4", "142 62 4, 120 84 4, 100 92 4"]:
        mask = art.tube(path, "rope", puff=2.4, bias=0.08)
        art.bands(path, 4, -1, mask, bulge=0.6)
    knot = art.tube("99 88 9, 101 90 9", "rope", puff=3.5, bias=0.1)
    art.crease("96 86, 103 92", -2, knot)
    for path in ["98 93 3, 94 101 2", "103 93 3, 106 102 2"]:
        art.tube(path, "rope", puff=2)


def hands(art: Art):
    """Kościste palce zaciśnięte na linach przy piersi."""
    for x0, y0, flip in [(32, 112, 1), (94, 110, -1)]:
        art.shape(f"{x0 - 11 * flip} {y0 + 2}, {x0 - 7 * flip} {y0 - 7}, {x0 + 5 * flip} {y0 - 7}, {x0 + 9 * flip} {y0 + 3}, {x0 + 6 * flip} {y0 + 14}, {x0 - 9 * flip} {y0 + 14}", "skin", puff=7, bias=0.04)
        for k in range(4):
            y = y0 - 5 + k * 5
            finger = art.tube(f"{x0 - 8 * flip} {y} 4.6, {x0 + 1 * flip} {y - 1} 4.8, {x0 + 8 * flip} {y + 1} 4", "skin", puff=2.6, bias=0.12)
            art.dots(f"{x0 + 8 * flip} {y}, {x0 + 8 * flip} {y + 1}", "bone", 2)
            art.crease(f"{x0} {y - 2}, {x0} {y + 2}", -1, finger)
    art.shape("21 124!, 42 124!, 44 136!, 18 136!", "coat", puff=5, bias=0.08)
    art.line("20 127, 43 127", "gold", 3)
    art.shape("83 122!, 105 122!, 108 136!, 82 136!", "coat", puff=5, bias=0.02)
    art.line("83 125, 106 125", "gold", 3)
    for text in ["4 110 5, 10 90 7, 6 74 4", "132 118 4, 138 100 6, 134 86 3"]:
        wisp(art, text)
