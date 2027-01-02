"""Goblin Eskimos: konstruktor w futrzanym kapturze, z goglami, kluczem i piecykiem na plecach."""

import math

from frost_parts import flakes, snow, strokes, tufts, wisp
from pixel_art import Art

RAMPS = {
    "sky": "4c7894 5c8aa4 709cb4 86aec2 a0c2d2 bcd6e0",
    "snow": "6c90b0 98b6ce bed4e4 dceaf3 f2f8fc ffffff",
    "goblin": "0e2410 1e4418 346822 52902c 7ab43c a6d05a d0ea88",
    "nose": "2a3414 5c6c24 8c9a34 b8b04c e0cc74",
    "coat": "26180e 4a3220 6e4e32 92704a b2926a ccae86 e4cca8",
    "patch": "221c14 443c2c 645a42 847a5c a49a78",
    "fur": "4c3a2c 8a7460 b6a088 d8c6ac eee2cc fffaec",
    "leather": "1c0c08 3e1e12 623220 8a4a2c b06a3e",
    "brass": "2a1808 5c3810 926020 c4903a e8c060 fff0a8",
    "steel": "16181e 363c48 5e6674 8e98a6 c0c8d2 f2f6fa",
    "iron": "12141a 242830 3a404c 565e6c 7a8494",
    "glass": "3c3224 6e6650 94a098 b8c8c4 e8f4f4",
    "hot": "4a100c 9c2410 e04a18 ff8a28 ffc850 fff4b0",
    "flame": "a82410 e84c14 ff8420 ffb834 ffe468 fffce0",
    "eye": "140c08 a85c10 f0a820 ffe060 fff8d0",
    "tooth": "3c2c18 b09c70 e0d4ac fcf6dc",
}

EYE_NEAR = """
kkk..........
.kkkkkkkk....
kkaAykAakkk..
.kaAkkAAakkk.
.kkaAkAaak.k.
...kkkkkk....
"""

EYE_FAR = """
.......kkk.
...kkkkkkkk
.kkkAykAakk
kkaAAkkAak.
.kkaaAkAk..
...kkkkk...
"""

INK = {"k": ("eye", 0), "a": ("eye", 1), "A": ("eye", 2), "y": ("eye", 4)}


def draw(art: Art):
    background(art)
    backpack(art)
    coat(art)
    hood(art)
    ears(art)
    face(art)
    goggles(art)
    straps(art)
    wrench(art)
    mittens(art)
    flakes(art, 21, 26, avoid=art.area("24 30!, 72 30!, 72 84!, 24 84!") | art.area("96 10!, 140 10!, 140 132!, 96 132!"))


def background(art: Art):
    art.field(0.25 + art.ys / 170 + (art.noise(5, 9, (4, 0.7)) - 0.5) * 0.45, "sky")
    for text in ["0 30 6, 16 26 10, 30 32 6", "96 12 3, 112 18 7, 144 10 6"]:
        wisp(art, text)
    snow(art, "0 92!, 30 90!, 144 86!, 144 132!, 0 132!", bias=0.06, puff=10)
    igloo = art.shape("-14 100!, -12 78, -4 62, 6 60, 14 68, 19 82, 21 98!", "snow", puff=10, bias=0.0)
    for line in ["-4 70, 6 69, 15 72", "-6 80, 8 78, 18 82", "-6 90, 18 91", "4 60, 5 69", "10 70, 11 78", "0 80, 0 90", "14 80, 15 90", "8 91, 8 98"]:
        art.crease(line, -2, igloo)
    art.shape("-4 98!, -3 86, 3 83, 7 88, 8 98!", "sky", flat=0, outline=1)
    wisp(art, "130 50 3, 136 42 6, 142 34 8", 2)


def backpack(art: Art):
    """Piecyk: kocioł z mosiądzu, rozżarzona spirala, komin z płomieniem i manometr."""
    for radius, delta in [(26, 1), (17, 1)]:
        art.shift((art.glow(121, 30, radius) > art.dither * 0.5) & (art.ys < 52), delta)
    tank = art.shape("99 62!, 133 62!, 134 134!, 99 134!", "iron", puff=12, light=(-0.5, -0.3), bias=0.05)
    art.shape("112 69!, 131 69!, 131 97!, 112 97!", "leather", puff=6, bias=-0.1)
    art.shape("112 99!, 133 99!, 134 120!, 114 120!", "brass", puff=8, light=(-0.6, -0.2), bias=-0.2)
    dome = art.shape("99 63!, 101 56, 110 52, 124 52, 131 57, 134 63!", "brass", puff=9, bias=0.02)
    for line in ["112 53, 109 62", "124 53, 127 62"]:
        art.crease(line, -1, dome)
    art.shape("112 62!, 134 62!, 134 69!, 112 69!", "brass", puff=3, bias=0.1)
    art.dots("116 65, 123 65, 130 65", "brass", 0)
    art.dots("116 64, 123 64, 130 64", "brass", 5)
    art.shape("94 64!, 110 62!, 113 82!, 108 86!, 104 72!", "iron", puff=4, bias=0.12)
    # Spirala grzejna
    art.flame("123 71!, 130 71!, 130 97!, 123 97!", "flame", 1.0, base=1)
    for y in (75, 82, 89, 95):
        art.tube(f"120 {y + 1} 3, 127 {y + 2} 3.4, 134 {y - 1} 3, 134 {y - 3} 2", "hot", puff=2, bias=0.22)
    # Komin i płomień
    art.shape("115 42!, 123 42!, 124 53!, 114 53!", "iron", puff=3, bias=0.05)
    art.dots("117 47, 117 48, 117 46, 121 47, 121 48, 121 46", "hot", 4)
    art.shape("113 38!, 126 38!, 123 44!, 116 44!", "brass", puff=3, bias=0.05)
    art.shape("112 37!, 127 37!, 127 39!, 112 39!", "brass", flat=3)
    art.flame("114 38!, 111 31, 113 25!, 116 28, 117 20, 115 15!, 120 18, 121 11, 124 6!, 126 15, 125 21, 129 24!, 130 31, 126 38!", "flame", 1.3)
    for x, y in [(112, 12), (120, 4), (128, 8), (131, 14), (109, 31), (133, 29), (106, 35), (138, 15), (138, 62), (139, 78), (137, 92), (131, 20)]:
        art.dots(f"{x} {y}, {x} {y + 1}", "flame", 3)
    # Rury, zawór i manometr
    art.tube("96 46 4, 105 46 4, 109 48 4, 109 54 4", "hot", puff=2.5, bias=0.12)
    art.tube("95 46 4, 100 46 4", "iron", puff=2.5, bias=0.1)
    art.shape("105 53!, 113 53!, 113 57!, 105 57!", "brass", puff=2)
    art.tube("126 58 3, 129 52 3", "iron", puff=2, bias=0.15)
    art.tube("127 51 3, 132 51 3", "iron", puff=2, bias=0.2)
    art.tube("132 104 11, 132 104 11", "brass", puff=3, bias=0.1)
    art.tube("132 104 7, 132 104 7", "steel", flat=5, outline=None)
    art.line("132 104, 134 101", "hot", 1)
    art.dots("129 104, 132 107, 135 105", "steel", 1)
    art.tube("131 114 5, 137 115 4, 137 121 4, 130 122 5", "hot", puff=2.5, bias=0.08)
    for y in (114, 122):
        art.tube(f"130 {y} 5, 131 {y} 5", "brass", puff=2, bias=0.1)
    return tank


def coat(art: Art):
    body = art.shape("26 84!, 46 90!, 72 84!, 92 78, 104 76, 112 86, 116 98, 124 110, 124 134!, 4 134!, 8 116, 18 102", "coat", puff=14, bias=0.02)
    # Rękawy oddzielone ciemnym fałdem i łata na ramieniu
    sleeve = art.shape("86 90!, 94 80, 104 76, 112 86, 117 100, 125 112, 125 134!, 96 134!, 92 112, 88 104", "coat", puff=12, bias=0.05)
    left = art.shape("27 86!, 22 94, 12 108, 6 120, 7 134!, 30 134!, 32 110, 32 94!", "coat", puff=10, bias=0.06)
    patch = art.shape("100 82!, 112 86!, 117 98!, 106 100!, 99 92!", "patch", puff=8, bias=0.1, outline=1)
    for x, y in [(100, 84), (100, 88), (102, 94), (105, 98), (109, 99), (114, 97), (116, 92), (113, 87), (107, 84)]:
        art.dots(f"{x} {y}, {x + 1} {y + 1}", "coat", 0)
    for line in ["98 112, 108 108, 118 110", "104 120, 112 114, 122 116", "90 96, 96 100, 100 108"]:
        art.crease(line, -1, sleeve)
    for line in ["12 112, 20 108, 28 110", "10 122, 16 116"]:
        art.crease(line, -1, left)
    # Poła i futrzana listwa na środku
    art.crease("38 92, 40 110, 38 132", -1, body)
    art.crease("80 100, 82 132", -1, body)
    art.shape("48 92!, 60 90!, 58 110!, 56 134!, 44 134!, 46 112!", "fur", puff=5, bias=0.02)
    tufts(art, "46 94, 45 112, 44 132", "fur", 3, (-1, 0.5), seed=4, bias=0.02)
    tufts(art, "59 94, 57 112, 56 132", "fur", 3, (1, 0.5), seed=5, bias=-0.08)
    for x in (41, 64):
        art.line(f"{x} 91, {x} 100", "leather", 3)
        art.shape(f"{x - 1} 100!, {x + 2} 100!, {x + 2} 105!, {x - 1} 105!", "brass", puff=2)
    snow(art, "94 79!, 99 75, 106 75, 109 80!, 102 79", puff=3)
    return patch


def hood(art: Art):
    shell = art.shape("22 38, 28 20, 40 9, 54 4, 72 5, 84 11, 90 19, 88 26, 90 34, 95 46, 96 58, 90 68, 78 80, 60 88!, 30 84!, 20 62", "coat", puff=14, bias=0.02)
    for line in ["38 12, 46 9, 52 4", "60 12, 70 7, 82 12", "70 7, 78 18, 88 24", "84 30, 90 40, 88 58"]:
        art.line(line, "coat", 1, shell)
    art.shift(art.area("84 12!, 92 20!, 96 50!, 90 68!, 84 66!, 90 40!") & shell, -1)
    art.crease("89 20, 88 27, 92 36, 95 48, 94 60", 2, shell)
    # Puszysty kołnierz: pierścień kłaków dookoła twarzy
    ring = art.shape("17 50, 19 32, 27 19, 38 12, 52 10, 66 13, 78 24, 85 40, 86 54, 81 68, 71 80, 60 90, 50 96, 38 88, 26 78, 18 66", "fur", puff=12, bias=0.1, dither=0.12)
    strokes(art, ring, lambda x, y: (x - 51, y - 54), 130, 6, 6)
    for i in range(44):
        angle = math.tau * i / 44
        x, y = 51.5 + 33 * math.cos(angle), 53 + 41 * math.sin(angle)
        tufts(art, f"{x} {y}, {x + 0.1} {y}", "fur", 6, (math.cos(angle) + 0.25, math.sin(angle)), every=20, width=6, bias=0.16 - 0.26 * max(math.cos(angle - 0.7), 0), seed=i)
    for outline in ["30 21!, 36 15, 40 16, 36 21", "56 14!, 64 15, 68 21, 62 20", "20 34!, 24 27, 26 30, 22 38", "52 4!, 60 1, 72 4, 78 9!, 66 7", "24 64!, 30 72, 28 76!"]:
        snow(art, outline, puff=3, outline=None)
    art.shape("26 50, 28 38, 36 31, 50 27, 63 31, 71 42, 73 56, 69 70, 59 81, 49 87, 38 80, 29 67", "leather", flat=1, outline=0)


def ears(art: Art):
    art.shape("20 52!, 15 48, 9 40, 4 35!, 13 38, 21 44!", "goblin", puff=4, bias=-0.02)
    art.crease("9 38, 15 42, 19 49", -1)
    far = art.shape("84 37!, 90 31, 98 27, 108 22!, 104 34, 98 46, 90 55!, 86 50", "goblin", puff=5, bias=0.06)
    art.shape("89 42!, 96 34, 105 26!, 101 36, 95 46, 89 50!", "nose", puff=5, bias=-0.06, outline=None)
    art.crease("88 48, 94 40, 104 27", -1, far)
    snow(art, "87 35!, 90 29, 98 26, 96 29, 91 32", puff=2)


def face(art: Art):
    skin = art.shape("28 50, 31 44, 40 41, 56 41, 66 44, 70 54, 69 66, 62 76, 54 83, 46 83, 38 76, 32 67, 29 59", "goblin", puff=12, bias=0.1, light=(-0.5, -0.5))
    # Oczodoły, kości policzkowe i zmarszczki od uśmiechu
    for outline in ["30 52, 36 51, 41 55, 38 59, 32 57", "51 50, 58 46, 64 48, 62 54, 54 56", "66 46, 70 54, 69 68, 62 76, 64 62"]:
        art.shift(art.area(outline) & skin, -1)
    for outline in ["54 57, 62 55, 66 58, 62 62, 56 61", "31 59, 36 60, 37 65, 33 65", "46 76, 54 76, 52 80, 48 80"]:
        art.shift(art.area(outline) & skin, 1)
    for line in ["36 62, 37 68, 41 72", "54 62, 60 62, 65 65", "31 57, 35 59, 39 58", "53 57, 58 57, 63 54", "47 79, 52 79", "42 46, 42 50", "45 45, 45 49"]:
        art.crease(line, -2, skin)
    for line in ["31 49, 36 50, 41 53", "31 48, 36 49, 42 52", "50 50, 55 46, 62 44", "49 51, 54 47, 61 45"]:
        art.line(line, "goblin", 0)
    art.stamp(EYE_NEAR, 30, 52, INK)
    art.stamp(EYE_FAR, 51, 48, INK)
    # Nos jak ogórek, z rumianym czubkiem
    nose = art.shape("42 50!, 47 51, 50 57, 53 61, 51 65, 47 65, 44 70, 40 70, 38 65, 40 58", "nose", puff=5, bias=0.12)
    art.crease("41 62, 40 67", 1, nose)
    art.dots("49 64, 50 64, 48 65", "nose", 0)
    # Szeroki uśmiech
    grin = art.shape("40 71!, 46 72, 54 70, 61 63!, 60 69, 55 74, 47 75!, 42 75", "tooth", flat=2, outline=0)
    art.put(art.area("40 74!, 48 75, 56 73, 61 66!, 60 70, 55 75, 46 76!") & grin, "tooth", 1)
    for line in ["44 71, 44 75", "47 72, 47 75", "50 71, 50 75", "53 70, 54 74", "56 68, 57 73", "59 65, 59 70"]:
        art.line(line, "tooth", 0, grin)
    art.put(art.area("44 71!, 47 71!, 47 76!, 44 76!") & grin, "eye", 0)
    art.line("61 62, 63 60", "goblin", 0)
    art.line("39 70, 38 72", "goblin", 0)


def goggles(art: Art):
    art.shape("24 40!, 34 34, 50 31, 64 32, 71 40!, 70 45!, 60 43, 44 42, 30 47!, 25 47!", "leather", puff=4, bias=0.05)
    for x, y, rx, ry in [(29, 37, 7.5, 8.5), (52, 33, 8.5, 8.5)]:
        ring = lambda k: ", ".join(f"{x + rx * k * a} {y + ry * k * b}" for a, b in [(1, 0), (0.71, 0.71), (0, 1), (-0.71, 0.71), (-1, 0), (-0.71, -0.71), (0, -1), (0.71, -0.71)])
        art.shape(ring(1.0), "brass", puff=2.6, bias=0.12)
        glass = art.shape(ring(0.7), "glass", flat=2, outline=0)
        art.put(art.area(f"{x - rx} {y + 2}!, {x + rx} {y - 1}!, {x + rx} {y + ry}!, {x - rx} {y + ry}!") & glass, "glass", 1)
        art.put(art.area(f"{x - 3} {y + 6}!, {x - 1} {y + 1}, {x + 3} {y + 1}, {x + 4} {y + 6}!") & glass, "brass", 2)
        for offset in (-3, 0):
            art.line(f"{x + offset - 1} {y + 2}, {x + offset + 3} {y - 4}", "glass", 4, glass)
        art.dots(f"{x - 5} {y - 5}, {x + 5} {y + 5}", "brass", 5)
    art.shape("37 33!, 43 32!, 43 38!, 37 39!", "leather", puff=2, bias=0.2)


def straps(art: Art):
    belt = art.shape("92 66!, 102 70!, 90 84, 84 96, 83 104!, 72 104!, 75 90, 82 76", "leather", puff=5, bias=0.1)
    art.crease("94 69, 84 82, 78 94, 76 103", 1, belt)
    art.crease("99 71, 88 84, 81 96, 80 103", -1, belt)
    art.shape("30 86!, 36 88!, 35 112!, 29 112!", "leather", puff=4, bias=0.05)
    for x, y, w in [(72, 89, 11), (29, 94, 7)]:
        art.shape(f"{x} {y}!, {x + w} {y}!, {x + w} {y + w - 1}!, {x} {y + w - 1}!", "steel", puff=2, bias=0.25)
        art.shape(f"{x + 2} {y + 2}!, {x + w - 2} {y + 2}!, {x + w - 2} {y + w - 3}!, {x + 2} {y + w - 3}!", "leather", flat=3, outline=None)
        art.line(f"{x + w / 2} {y + 1}, {x + w / 2} {y + w / 2}", "steel", 4)
    snow(art, "82 80!, 85 77, 88 79!, 84 82", puff=2, outline=None)


def wrench(art: Art):
    art.tube("30 130 6, 44 114 6, 50 107 6", "steel", puff=3, bias=0.12)
    art.crease("36 122, 47 109", 1)
    head = art.shape("47 110!, 46 102, 50 98!, 56 97!, 53 101!, 53 105!, 57 105!, 60 101!, 62 106, 58 112, 52 113!", "steel", puff=4, bias=0.16)
    art.dots("51 107, 52 108, 53 109", "steel", 1)
    return head


def mittens(art: Art):
    left = art.shape("21 122, 24 112, 32 108, 40 109, 46 114, 51 120, 49 127, 42 126, 40 134!, 22 134!", "patch", puff=8, bias=0.12)
    art.shape("42 116!, 48 116, 52 122, 49 127, 43 125!", "patch", puff=4, bias=0.05)
    for line in ["28 112, 27 122, 29 132", "34 111, 35 122"]:
        art.crease(line, -1, left)
    cuff = art.shape("10 120, 14 110, 24 107, 28 110, 22 116, 20 126, 21 134!, 11 134!", "fur", puff=6, bias=0.1)
    strokes(art, cuff, lambda x, y: (-0.6, 1), 16, 5, 7)
    tufts(art, "11 118, 15 109, 24 106", "fur", 4, (-0.6, -0.8), seed=8, bias=0.1)
    right = art.shape("66 108, 72 103, 82 104, 91 110, 94 120, 92 130, 84 132, 72 131, 67 124", "patch", puff=10, bias=0.12)
    for line in ["68 108, 76 111, 86 110", "74 114, 73 128", "82 114, 82 130"]:
        art.crease(line, -1, right)
    fur = art.shape("90 112!, 95 106, 102 107, 105 116, 104 126, 98 134!, 88 134!, 94 124", "fur", puff=6, bias=0.1)
    strokes(art, fur, lambda x, y: (0.6, 1), 16, 5, 9)
    tufts(art, "96 106, 104 112, 105 124", "fur", 4, (1, -0.2), seed=10, bias=0.02)
    snow(art, "70 106!, 76 103, 84 105!, 78 107", puff=2, outline=None)
    snow(art, "28 111!, 34 108, 40 110!, 34 112", puff=2, outline=None)
