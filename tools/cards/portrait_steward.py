"""Goblin Zarządca: lokaj w monoklu i fraku, z pękiem kluczy i księgą, z której bije magia."""

from pixel_art import Art
from portrait_parts import candle

RAMPS = {
    "wall": "120c16 1c1420 2a1e2c 3a2a38 4c3846",
    "wood": "140a08 2a1610 46281a 643c26 845436 a87248",
    "books": "1a0e18 40202c 6c3038 2c4450 4a6a5a 8a6a34",
    "goblin": "0e2410 1e4418 346822 52902c 7ab43c a6d05a d0ea88",
    "nose": "2a3414 5c6c24 8c9a34 b8b04c e0cc74",
    "hair": "0c0a10 1a1620 2e2836 463e50 6c6278",
    "coat": "0c0816 1c142e 302248 483466 664c8a 8a6cb0",
    "vest": "2a0c14 54182a 84283c b04250 d86c6c",
    "shirt": "4c4a64 8a88a4 bcbacc e2e0e8 ffffff",
    "gold": "2c1808 64400e a07018 d8a62c f8d860 fff8c0",
    "paper": "4a3218 8c6a3c c0a068 e4cc98 f8ecc8 fffbe8",
    "leather": "1c0c08 3e1e12 623220 8a4a2c b06a3e",
    "magic": "2a0c5a 5a22a8 8c48ec b888ff e0c8ff ffffff",
    "eye": "140c08 a85c10 f0a820 ffe060 fff8d0",
    "tooth": "3c2c18 b09c70 e0d4ac fcf6dc",
    "glass": "3a4a6a 7c9cc0 b4d4ec e8faff ffffff",
    "wax": "6a5a40 b0a078 e0d4ac fbf6dc",
    "light": "a04810 e08020 ffb840 ffe080 fffbd8",
}

EYE_NEAR = """
..kkkkkkk..
.kkaAAAakkk
kkaAykAAak.
.kaAkkAAak.
.kkaAkAak..
...kkkkk...
"""
EYE_FAR = """
.kkkkkkk...
kkaAAAakkk.
.kaAykAAakk
.kaAkkAAak.
..kaAkAak..
...kkkkk...
"""
INK = {"k": ("eye", 0), "a": ("eye", 1), "A": ("eye", 2), "y": ("eye", 4)}


def draw(art: Art):
    background(art)
    coat(art)
    ears(art)
    head(art)
    hair(art)
    monocle(art)
    bow(art)
    book(art)
    keys(art)
    magic(art)


def background(art: Art):
    art.field(0.3 + art.glow(120, 24, 70, 60) * 0.5 + (art.noise(3, 6) - 0.5) * 0.2, "wall")
    # Regały z księgami po obu stronach
    for top in (-8, 30, 68):
        x = 0
        widths = [6, 5, 8, 5, 7, 6, 5, 9, 6, 5, 7, 8, 5, 6, 7, 5, 8, 6, 5, 7, 6, 8]
        for i, w in enumerate(widths):
            h = 22 + (i * 7 + top) % 9
            if x + w > 146:
                break
            tone = [1, 2, 3, 4, 2, 5, 1, 3][(i * 3 + top // 8) % 8]
            mask = art.area(f"{x} {top + 32 - h}!, {x + w} {top + 32 - h}!, {x + w} {top + 32}!, {x} {top + 32}!")
            art.put(mask, "books", tone)
            art.line(f"{x} {top + 32 - h}, {x} {top + 31}", "books", 0)
            art.line(f"{x + 1} {top + 36 - h}, {x + w - 1} {top + 36 - h}", "gold", 1)
            x += w
        art.shape(f"-2 {top + 32}!, 146 {top + 32}!, 146 {top + 37}!, -2 {top + 37}!", "wood", puff=3, bias=-0.1)
    art.shift((art.ramp == art.names.index("books")) & (art.glow(120, 30, 90, 80) < 0.55), -1)
    for radius in (34, 22):
        art.shift((art.glow(126, 18, radius) > art.dither * 0.6) & (art.ramp != art.names.index("gold")), 1)
    candle(art, 126, 29, 12)


def coat(art: Art):
    body = art.shape("20 134!, 24 112, 34 98, 50 90, 84 90, 102 98, 112 112, 116 134!", "coat", puff=13, bias=0.02)
    for line in ["38 100, 34 116, 36 132", "98 102, 102 118, 100 132"]:
        art.crease(line, -1, body)
        art.crease(", ".join(f"{float(x) - 1} {y}" for x, y in (p.split() for p in line.split(","))), 1, body)
    # Gors, kamizelka i wyłogi
    art.shape("54 90!, 80 90!, 74 134!, 60 134!", "shirt", puff=8, bias=0.1)
    vest = art.shape("50 104!, 58 108!, 66 126!, 75 108!, 84 104!, 86 134!, 48 134!", "vest", puff=7, bias=0.0)
    art.crease("66 126, 66 134", -2, vest)
    for y in (129,):
        art.tube(f"70 {y} 3.4, 70 {y} 3.4", "gold", puff=2, bias=0.1)
    left = art.shape("50 92!, 55 90!, 54 106!, 62 134!, 50 134!, 40 112!, 46 108!, 38 104!", "coat", puff=4, bias=0.16)
    right = art.shape("80 90!, 86 92!, 98 104!, 90 108!, 96 112!, 84 134!, 73 134!, 80 106!", "coat", puff=4, bias=0.08)
    for line, mask in [("54 92, 52 106, 60 132", left), ("82 92, 82 106, 75 132", right)]:
        art.line(line, "gold", 3, mask)
    art.tube("44 116 3, 44 116 3", "gold", puff=2, bias=0.1)
    # Epolety lokaja ze sznurem
    for outline in ["26 108!, 32 99, 44 94, 46 99, 36 105, 29 113!", "92 94, 104 99, 110 108!, 107 113!, 100 105, 90 99"]:
        mask = art.shape(outline, "gold", puff=3, bias=-0.05)
        art.shift(mask & ((art.xs + art.ys) % 3 == 0), -1)


def ears(art: Art):
    near = art.shape("42 48!, 34 38, 22 30, 8 26!, 14 36, 20 48, 30 58, 42 62!", "goblin", puff=5, bias=0.06)
    art.shape("40 52!, 30 43, 16 31!, 22 43, 32 54, 40 58!", "nose", puff=5, bias=-0.08, outline=None)
    art.crease("38 54, 28 44, 17 32", -1, near)
    far = art.shape("90 46!, 98 36, 110 28, 126 22!, 120 34, 112 46, 102 56, 90 60!", "goblin", puff=5, bias=0.0)
    art.shape("92 50!, 102 41, 118 28!, 110 42, 101 52, 92 56!", "nose", puff=5, bias=-0.14, outline=None)
    art.crease("94 52, 104 43, 117 29", -1, far)
    # Kolczyk i wyszczerbienie
    art.tube("22 46 2, 20 50 2, 23 53 2, 26 51 2", "gold", puff=1.5, bias=0.2)
    art.shape("112 27!, 117 31!, 117 26!", "wall", flat=1, outline=None)


def head(art: Art):
    art.shape("56 82!, 78 82!, 80 96!, 54 96!", "goblin", puff=6, bias=-0.25)
    skin = art.shape("40 46, 44 32, 54 25, 68 23, 82 27, 91 38, 92 52, 88 64, 82 74, 74 84, 64 86, 55 80, 47 70, 42 58", "goblin", puff=14, bias=0.08, light=(-0.5, -0.55))
    # Oczodoły, policzki, kości jarzmowe
    for outline in ["46 47, 56 46, 63 52, 60 60, 50 59, 45 54", "70 51, 78 44, 89 46, 89 54, 82 60, 73 58"]:
        art.shift(art.area(outline) & skin, -1)
    for outline in ["47 63, 56 62, 58 68, 52 70", "78 62, 87 60, 86 66, 79 69", "62 79, 72 79, 70 84, 64 84"]:
        art.shift(art.area(outline) & skin, 1)
    for line in ["50 66, 53 73, 58 78", "87 62, 84 70, 79 76", "46 42, 54 41, 61 45", "72 44, 80 39, 88 40", "54 35, 66 33, 78 35", "58 31, 67 29, 76 31"]:
        art.crease(line, -1, skin)
    # Brwi: jedna uniesiona z wyższością
    art.tube("44 46 2.4, 52 43 3.6, 62 48 3", "hair", puff=2, bias=0.1)
    art.tube("71 42 3, 80 34 3.6, 90 37 2.2", "hair", puff=2, bias=0.1)
    art.stamp(EYE_NEAR, 48, 49, INK)
    art.stamp(EYE_FAR, 75, 46, INK)
    # Długi, zakrzywiony nos
    nose = art.shape("62 47!, 71 46!, 74 56, 79 63, 78 70, 72 73, 66 71, 60 72, 57 67, 60 58", "goblin", puff=6, bias=0.16)
    art.shift(art.area("70 48!, 75 56, 80 64, 78 71, 72 73, 72 62") & nose, -1)
    tip = art.area("60 64, 68 62, 76 65, 76 71, 68 73, 59 71") & nose
    art.put(tip, "nose", 3)
    art.put(art.area("61 64, 68 62, 72 65, 68 68, 61 68") & nose, "nose", 4)
    art.dots("62 70, 63 70, 73 71, 74 70", "nose", 0)
    art.dots("58 60, 79 57, 83 65, 51 62", "goblin", 2)
    # Krzywy, zadowolony uśmiech z kłem
    art.line("54 75, 60 78, 68 78, 77 75, 83 69", "goblin", 0)
    art.line("84 68, 85 66", "goblin", 0)
    art.line("58 80, 66 81, 74 79", "goblin", 2, skin)
    art.shape("59 78!, 62 78!, 60.5 73!", "tooth", flat=3)
    art.shape("76 76!, 79 75!, 78 71!", "tooth", flat=3)


def hair(art: Art):
    """Ulizana fryzura z przedziałkiem i bokobrody."""
    mass = art.shape("41 46!, 40 34, 46 22, 58 15, 72 14, 86 20, 93 32, 92 46!, 88 38, 80 30, 70 28, 62 31, 52 30, 46 36", "hair", puff=8, bias=0.05)
    art.strands("62 16, 50 22, 42 40", "63 30, 54 29, 46 37", 5, [1, -1], mass)
    art.strands("64 15, 82 19, 92 40", "64 29, 78 28, 88 38", 6, [1, -1], mass)
    art.line("63 15, 63 30", "hair", 0, mass)
    art.line("50 21, 46 28", "hair", 4, mass)
    art.line("74 17, 82 21", "hair", 4, mass)
    for outline in ["41 44!, 45 44!, 46 60, 43 62!, 41 54", "92 42!, 88 42!, 88 58, 91 60!"]:
        art.shape(outline, "hair", puff=3, bias=0.0)


def monocle(art: Art):
    x, y, r = 81, 49, 9
    ring = lambda k: ", ".join(f"{x + r * k * a:.1f} {y + r * k * b:.1f}" for a, b in [(1, 0), (0.71, 0.71), (0, 1), (-0.71, 0.71), (-1, 0), (-0.71, -0.71), (0, -1), (0.71, -0.71)])
    rim = art.area(ring(1.0)) & ~art.area(ring(0.74))
    edge = art.area(ring(1.14)) & ~art.area(ring(1.0))
    art.put(edge, "gold", 0)
    art.put(rim, "gold", 3)
    art.put(rim & (art.xs + art.ys < x + y - 4), "gold", 5)
    art.put(rim & (art.xs + art.ys > x + y + 5), "gold", 2)
    for dx in (-4, -2):
        art.line(f"{x + dx - 1} {y + 3}, {x + dx + 4} {y - 5}", "glass", 3 if dx == -4 else 2, art.area(ring(0.72)))
    # Łańcuszek do butonierki
    chain = "89 53, 95 64, 97 78, 94 92, 90 100"
    art.line(chain, "gold", 4)
    art.put(art.line_mask(chain) & (art.ys % 3 == 0), "gold", 1)


def bow(art: Art):
    for outline in ["52 88!, 60 92!, 58 102!, 48 98!", "82 88!, 74 92!, 76 102!, 88 98!"]:
        art.shape(outline, "shirt", puff=3, bias=0.12)
    for outline in ["66 96, 56 90!, 50 93, 51 102, 56 105!", "67 96, 78 90!, 84 93, 83 102, 78 105!"]:
        mask = art.shape(outline, "vest", puff=4, bias=0.12)
        art.crease("54 97, 62 97" if outline.startswith("66") else "72 97, 80 97", -1, mask)
    art.tube("66.5 97 6, 66.5 98 6", "vest", puff=3, bias=0.24)


def book(art: Art):
    """Otwarta księga unosi się nad dłonią."""
    art.shape("84 116!, 110 120!, 138 108!, 140 118!, 112 132!, 84 126!", "leather", puff=3, bias=0.05)
    left = art.shape("86 104!, 98 103, 111 111!, 112 127!, 99 120, 86 121!", "paper", puff=8, bias=0.2)
    right = art.shape("111 111!, 120 101, 136 95!, 138 112!, 123 117, 112 127!", "paper", puff=8, bias=0.26)
    for k in range(4):
        art.line(f"90 {108 + k * 3}, 98 {107 + k * 3}, 107 {113 + k * 3}", "paper", 1, left)
        art.line(f"116 {110 + k * 3}, 123 {104 + k * 3}, 133 {100 + k * 3}", "magic", 1, right)
    art.line("111 111, 112 127", "leather", 1)
    for corner in ["137 95, 139 98", "85 104, 85 107"]:
        art.line(corner, "gold", 4)
    # Palce podtrzymujące grzbiet
    for finger in ["98 134 5, 98 127 4.4, 99 123 3.4", "106 134 5, 106 129 4.4, 106 126 3.4", "116 134 5, 116 129 4.4, 117 125 3.4"]:
        art.tube(finger, "goblin", puff=3, bias=0.14)
        x, y = finger.split(",")[2].split()[:2]
        art.dots(f"{x} {float(y) - 1}, {x} {y}", "nose", 4)
    art.shape("88 126!, 98 126!, 98 136!, 86 136!", "shirt", puff=3, bias=0.1)


def keys(art: Art):
    """Pęk kluczy na żelaznym kole w uniesionej dłoni."""
    for cx, cy, r, tone in [(22, 92, 11, 3)]:
        ring = lambda k: ", ".join(f"{cx + r * k * a:.1f} {cy + r * k * b:.1f}" for a, b in [(1, 0), (0.71, 0.71), (0, 1), (-0.71, 0.71), (-1, 0), (-0.71, -0.71), (0, -1), (0.71, -0.71)])
        band = art.area(ring(1.0)) & ~art.area(ring(0.74))
        art.put(art.area(ring(1.13)) & ~art.area(ring(0.62)), "gold", 0)
        art.put(band, "gold", tone)
        art.put(band & (art.xs + art.ys < cx + cy - 6), "gold", 5)
    for path, tooth in [("14 101 3, 9 124 3", (-4, 0)), ("21 104 3, 21 128 3", (4, 0)), ("29 101 3, 35 121 3", (4, -2))]:
        (x1, y1, _), (x2, y2, _) = [map(float, p.split()) for p in path.split(",")]
        for back in (0, 5):
            k = 1 - back / 24
            tx, ty = x1 + (x2 - x1) * k, y1 + (y2 - y1) * k
            art.tube(f"{tx} {ty} 2.6, {tx + tooth[0]} {ty + tooth[1]} 2.6", "gold", puff=1.5, bias=0.02)
        art.tube(path, "gold", puff=2, bias=0.14)
        art.tube(f"{x1} {y1} 7, {x1} {y1} 7", "gold", puff=3, bias=0.1)
        art.dots(f"{x1} {y1}, {x1} {y1 + 1}", "gold", 0)
    # Dłoń
    art.shape("30 92!, 42 96!, 38 112!, 28 106!", "shirt", puff=3, bias=0.1)
    art.shape("16 84, 22 77, 31 79, 36 87, 33 96, 24 96", "goblin", puff=6, bias=0.1)
    for finger in ["31 83 4.4, 23 83 4.4, 17 87 3.6", "31 87 4.4, 24 88 4.4, 18 92 3.6", "31 92 4.2, 25 93 4, 20 96 3.2"]:
        art.tube(finger, "goblin", puff=2.6, bias=0.14)
    art.dots("16 87, 17 88, 17 92, 18 93, 19 96", "nose", 4)


def magic(art: Art):
    """Płomień czarów bije z rozłożonych stron, a dookoła lecą iskry."""
    for radius in (26, 16):
        art.shift((art.glow(113, 84, radius) > art.dither * 0.7) & (art.ramp == art.names.index("books")), 1)
    art.flame("104 110!, 101 98, 106 88, 104 76!, 110 82, 113 72, 111 60!, 119 72, 121 82, 126 76!, 125 90, 123 100, 120 109!", "magic", 1.9, base=1)
    for x, y in [(98, 86), (130, 84), (104, 66), (133, 70), (122, 62), (96, 98), (116, 50), (137, 88)]:
        art.dots(f"{x} {y}, {x - 1} {y}, {x + 1} {y}, {x} {y - 1}, {x} {y + 1}", "magic", 3)
        art.dots(f"{x} {y}", "magic", 5)
