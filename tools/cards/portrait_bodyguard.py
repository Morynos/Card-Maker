"""Ochroniarz: ork z karkiem szerszym od głowy, w za ciasnym garniturze i ze słuchawką w uchu."""

from pixel_art import Art

RAMPS = {
    "wall": "140a14 24121e 381c2a 502a38 6c3c48",
    "door": "120a0c 2a1416 4a2220 6e362a 8e5038",
    "skin": "0c1c14 1e3c24 345a30 54803c 7ca850 a8cc70 d4eca0",
    "suit": "06080e 10141e 1c2230 2c3446 424c60 606c80",
    "shirt": "3c4454 8c98a8 c4ccd4 eef2f2 ffffff",
    "tie": "20060c 5c101c 981c28 cc3c38 ec7458",
    "glass": "04060a 0c1018 1c2636 3c5470 80a4bc e8fcff",
    "tusk": "3c2c18 a08c60 dcc898 f8f0cc ffffff",
    "gold": "2c1808 64400e a07018 d8a62c f8d860 fff8c0",
    "hair": "08060a 16121a 2a2430 443c4c",
    "scar": "4c2024 8c4c44 c48868",
    "wire": "a8b0b8 e8f0f4",
    "light": "6a3a10 c07820 f0b040 ffe080 fffbd8",
    "rope": "2c0810 64142c a02c40 d45660",
}


def draw(art: Art):
    background(art)
    body(art)
    head(art)
    glasses(art)
    fists(art)


def background(art: Art):
    """Wejście dla gości: drzwi, kinkiety i aksamitny sznur."""
    art.field(0.22 + art.glow(12, 34, 50) * 0.7 + art.glow(133, 34, 50) * 0.6, "wall")
    for x in range(0, 144, 12):
        art.line(f"{x} 0, {x} 132", "wall", 0)
    for y in range(6, 132, 14):
        for x in range(6, 144, 12):
            art.dots(f"{x} {y}, {x - 1} {y + 1}, {x + 1} {y + 1}, {x} {y + 2}", "wall", 3)
    art.shape("28 134!, 28 -4!, 118 -4!, 118 134!", "door", puff=5, bias=-0.06)
    for x0, x1 in [(36, 69), (77, 110)]:
        art.shape(f"{x0} 6!, {x1} 6!, {x1} 70!, {x0} 70!", "door", puff=3, bias=-0.14)
    for x in (13, 132):
        art.tube(f"{x} 30 15, {x}.1 30 15", "light", puff=7, bias=0.3)
        art.shape(f"{x - 8} 36!, {x + 8} 36!, {x + 4} 46!, {x - 4} 46!", "gold", puff=3)
        art.tube(f"{x} 45 4, {x} 56 3", "gold", puff=2, bias=-0.05)
    for x in (8, 137):
        art.tube(f"{x} 92 6, {x} 136 6", "gold", puff=3, bias=-0.05)
        art.tube(f"{x} 90 10, {x}.1 90 10", "gold", puff=4, bias=0.08)


def body(art: Art):
    # Kark jak pień, szerszy od głowy
    neck = art.shape("36 62, 34 84, 24 98!, 120 98!, 110 84, 108 62", "skin", puff=14, bias=-0.1)
    for line in ["44 82, 50 96", "100 82, 94 96", "60 92, 66 98"]:
        art.crease(line, -1, neck)
    suit = art.shape("-6 134!, -4 112, 6 97, 24 88, 40 86!, 72 120!, 104 86!, 122 88, 138 98, 148 112, 150 134!", "suit", puff=17, bias=0.03)
    for line in ["20 104, 18 118, 24 132", "124 104, 127 118, 121 132", "30 96, 26 106", "114 96, 119 106"]:
        art.crease(line, -1, suit)
    for line in ["8 104, 14 98, 24 94", "112 91, 124 95"]:
        art.crease(line, 1, suit)
    shirt = art.shape("42 86!, 56 92, 72 97, 88 92, 102 86!, 78 134!, 66 134!", "shirt", flat=3)
    art.shift(art.area("42 86!, 72 97, 102 86!, 98 92, 72 104, 46 92") & shirt, -1)
    # Krawat, który ledwo się dopiął
    art.shape("66 98!, 79 98!, 77 107!, 69 107!", "tie", puff=3, bias=0.1)
    tie = art.shape("69 107!, 77 107!, 83 130, 82 136!, 64 136!, 63 130", "tie", puff=4, bias=0.04)
    for y in range(110, 136, 7):
        art.line(f"64 {y + 5}, 83 {y - 3}", "gold", 3, tie)
    for outline, bias in [("40 84!, 30 91, 38 103!, 46 101!, 42 108!, 64 136!, 68 128!", 0.14), ("104 84!, 114 91, 106 103!, 98 101!, 102 108!, 80 136!, 76 128!", 0.06)]:
        art.shape(outline, "suit", puff=4, bias=bias)
    # Kołnierzyk odstaje od karku
    art.shape("40 82!, 46 80, 68 97!, 60 105!, 44 92!", "shirt", flat=3)
    art.shape("104 82!, 98 80, 76 97!, 84 105!, 100 92!", "shirt", flat=2)
    # Przypinka
    art.tube("38 112 6, 38.1 112 6", "gold", puff=3, bias=0.1)
    art.dots("38 112, 37 112, 39 112, 38 111, 38 113", "tie", 2)


def head(art: Art):
    for outline, bias, inner in [("40 46, 30 40, 20 40!, 24 52, 31 62, 41 62", 0.04, "26 44, 31 48, 35 57"), ("104 44, 114 38, 125 37!, 121 50, 114 60, 104 62", -0.1, "119 42, 113 47, 110 56")]:
        ear = art.shape(outline, "skin", puff=4, bias=bias)
        art.crease(inner, -2, ear)
    skin = art.shape("42 44, 44 28, 54 18, 72 14, 90 17, 101 27, 104 44, 107 62, 108 76, 98 90, 84 96, 61 96, 46 91, 36 78, 38 62", "skin", puff=16, bias=0.05)
    # Żuchwa jak szuflada
    jaw = art.shape("38 74, 50 71, 72 74, 94 71, 107 73, 106 84, 96 94, 82 99, 62 99, 47 94, 39 84", "skin", puff=8, bias=0.07, outline=0)
    for outline in ["48 46, 70 50, 97 44, 98 52, 72 56, 48 54", "46 90, 72 95, 98 89, 84 99, 60 99"]:
        art.shift(art.area(outline) & skin, -1)
    for line in ["58 26, 72 24, 86 25", "56 32, 72 30, 90 31", "66 36, 67 43", "77 36, 76 43"]:
        art.crease(line, -1, skin)
    for outline in ["41 62, 52 60, 56 67, 44 70", "90 60, 103 60, 102 68, 92 68", "62 90, 80 90, 78 94, 64 94"]:
        art.shift(art.area(outline) & (skin | jaw), 1)
    art.line("72 89, 72 94", "skin", 1, jaw)
    # Włosy na jeża
    hair = art.shape("44 30!, 44 20, 54 10, 72 7, 91 10, 101 19, 102 30!, 92 21, 72 18, 54 21", "hair", puff=5, bias=0.06)
    for x in range(48, 100, 4):
        art.line(f"{x} {12 + abs(x - 72) // 5}, {x} {16 + abs(x - 72) // 4}", "hair", 3, hair)
    # Nos złamany kilka razy
    nose = art.shape("65 50!, 77 49!, 80 58, 85 66, 79 71, 66 71, 60 66, 65 58", "skin", puff=7, bias=0.12)
    art.crease("66 55, 76 57", -1, nose)
    art.dots("65 68, 66 68, 67 69, 78 68, 79 68, 77 69", "skin", 0)
    # Zaciśnięte usta z dolnymi kłami
    art.line("46 80, 56 77, 72 79, 88 77, 99 79", "skin", 0)
    art.line("52 79, 60 79, 72 81, 86 79, 94 79", "skin", 1)
    for path in ["54 84 8, 53 76 6, 51 66 2", "90 84 8, 92 76 6, 95 65 2"]:
        art.tube(path, "tusk", puff=4, bias=0.12)
    art.shape("50 75!, 57 74!, 57 78!, 50 79!", "gold", puff=2, bias=0.15)
    # Blizna i plaster
    art.line("92 20, 97 32, 95 40", "scar", 2)
    for x, y in [(93, 24), (96, 30), (96, 36)]:
        art.line(f"{x - 2} {y + 1}, {x + 2} {y - 1}", "scar", 1)
    # Słuchawka ze spiralnym kablem
    art.tube("112 54 6, 112.1 54 6", "suit", puff=3, bias=0.3)
    for i in range(13):
        y = 58 + i * 3
        x = 114 + (i % 2) * 3 - (i > 9) * (i - 9) * 2
        art.dots(f"{x} {y}, {x + 1} {y}, {x} {y + 1}, {x + 1} {y + 1}", "wire", i % 2)
        art.dots(f"{x - 1} {y}, {x + 2} {y + 1}", "suit", 0)


def glasses(art: Art):
    art.line("36 46, 48 46", "glass", 0)
    art.line("36 47, 48 47", "glass", 2)
    art.line("98 44, 110 46", "glass", 0)
    lens = art.shape("45 42!, 69 44!, 69 51, 64 58, 53 59, 47 53", "glass", flat=1)
    lens |= art.shape("75 44!, 100 41!, 98 52, 92 58, 81 58, 76 51", "glass", flat=1)
    art.line("68 45, 76 45", "glass", 0)
    art.line("68 46, 76 46", "glass", 3)
    for line, step in [("50 53, 58 45", 4), ("52 55, 61 46", 3), ("81 53, 89 45", 4), ("83 55, 92 45", 3)]:
        art.line(line, "glass", step, lens)
    art.dots("49 46, 50 46, 79 47, 80 47", "glass", 5)


def fists(art: Art):
    """Strzela palcami przed robotą."""
    for x, y, flip in [(26, 120, 1), (116, 121, -1)]:
        art.shape(f"{x - 16 * flip} {y + 16}!, {x - 17 * flip} {y - 2}, {x - 8 * flip} {y - 12}, {x + 10 * flip} {y - 11}, {x + 17 * flip} {y}, {x + 15 * flip} {y + 16}!", "skin", puff=9, bias=0.06)
        for k in range(4):
            px = x - 12 * flip + k * 8 * flip
            knuckle = art.tube(f"{px} {y - 8} 8, {px + 1 * flip} {y + 1} 8, {px + 1 * flip} {y + 7} 6", "skin", puff=3.6, bias=0.12)
            art.crease(f"{px - 2} {y - 3}, {px + 2} {y - 3}", -1, knuckle)
        art.tube(f"{x + 14 * flip} {y + 8} 8, {x + 2 * flip} {y + 10} 8, {x - 6 * flip} {y + 9} 7", "skin", puff=4, bias=0.16)
        art.line(f"{x - 7 * flip} {y - 1}, {x - 1 * flip} {y - 1}", "gold", 4)
        art.line(f"{x - 7 * flip} {y}, {x - 1 * flip} {y}", "gold", 2)
