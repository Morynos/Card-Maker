"""Zapalony Ogrodnik: wielki ognisty demon w za małym słomkowym kapeluszu, z nożycami do żywopłotu."""

from pixel_art import Art
from portrait_parts import horn

RAMPS = {
    "sky": "1c1a34 34285a 5c3a78 944e84 cc6e7c f09c74 ffcc8c",
    "hedge": "08160e 12301a 1e4c24 306c2e 4c8e3a 78b04a acd064",
    "demon": "26060a 5c1014 941e1a c8381e ec6030 fc9452 ffc88c",
    "lava": "7c1408 d83c10 ff7c1c ffb83c ffe878 fffce0",
    "straw": "3a2408 7c5414 b48828 dcb848 f4dc78 fff4b4",
    "band": "0e2432 1c4c60 348094 64b4bc",
    "overall": "0c1630 1c2e58 30508a 4c78b4 7ca4d4",
    "patch": "3a0c1c 84203c c84c5c f08c84",
    "horn": "18100c 3c2a20 685040 9c8468 ccb898 f0e4cc",
    "steel": "0e141c 2c3a48 566878 8ca0ac c0d0d6 f4fafa",
    "wood": "1a0e08 46281a 7a4e28 a87840 d0a464",
    "flower": "4c0c3c a8246c ec5c9c ffa4c4 fff0f4",
    "eye": "1a0804 c06c08 ffc820 fff4a0 ffffff",
    "tooth": "3c2418 b89c78 ecdcb8 fffbe8",
    "gold": "2c1808 64400e a07018 d8a62c f8d860 fff8c0",
}


def draw(art: Art):
    background(art)
    flames(art)
    body(art)
    head(art)
    hat(art)
    shears(art)
    hands(art)
    sparks(art)


def background(art: Art):
    art.field(0.15 + art.ys / 150 + (art.noise(8, 7, (4, 0.8)) - 0.5) * 0.25, "sky")
    # Żywopłoty przycięte w kule, jeden nadpalony
    for x, y, r in [(12, 74, 17), (8, 104, 24), (136, 70, 15), (134, 100, 23), (30, 120, 16), (112, 122, 16)]:
        bush = art.tube(f"{x} {y} {r * 2}, {x + 0.1} {y} {r * 2}", "hedge", puff=r * 0.8, bias=-0.06, dither=0.3)
        for k in range(r * 3):
            px, py = x - r + (k * 37) % (2 * r), y - r + (k * 23) % (2 * r)
            if 0 <= px < 143 and 0 <= py < 132 and bush[py, px] and bush[py, px + 1]:
                art.dots(f"{px} {py}, {px + 1} {py}", "hedge", 1 + (k % 3) * 2)
    for x, y in [(6, 92), (18, 104), (4, 112), (138, 94), (128, 106), (140, 110), (16, 70)]:
        art.dots(f"{x} {y - 1}, {x - 1} {y}, {x + 1} {y}, {x} {y + 1}", "flower", 3)
        art.dots(f"{x} {y}", "straw", 4)
    art.flame("128 62!, 126 52, 131 44!, 134 50, 138 40!, 143 52, 142 64!", "lava", 1.4)


def flames(art: Art):
    """Płomienie na barkach."""
    art.flame("14 92!, 12 78, 17 66!, 21 74, 24 56!, 30 68, 33 60!, 38 74, 38 90!", "lava", 1.7)
    art.flame("100 88!, 101 72, 106 60!, 110 70, 115 54!, 120 68, 125 64!, 127 78, 124 94!", "lava", 1.7)


def body(art: Art):
    torso = art.shape("8 134!, 8 112, 14 96, 28 84, 48 78, 90 78, 112 84, 126 96, 134 114, 136 134!", "demon", puff=17, bias=0.0)
    for line in ["36 88, 32 104, 36 122", "104 88, 110 104, 106 124"]:
        art.crease(line, -1, torso)
    # Pęknięcia, w których świeci żar
    for line in ["18 100, 23 105, 21 112, 26 118", "118 96, 114 103, 119 110", "122 118, 128 122", "24 92, 29 96"]:
        art.line(line, "lava", 3, torso)
        art.line(", ".join(f"{float(x) + 1} {y}" for x, y in (p.split() for p in line.split(","))), "lava", 1, torso)
    # Ogrodniczki z łatą i kwiatkiem
    bib = art.shape("42 108!, 98 108!, 104 134!, 36 134!", "overall", puff=7, bias=0.05)
    art.line("45 111, 95 111", "overall", 4, bib)
    for x in range(46, 96, 4):
        art.dots(f"{x} 114, {x + 1} 114", "straw", 3)
    for path in ["33 84 8, 42 96 8, 48 110 8", "106 84 8, 98 96 8, 92 110 8"]:
        art.tube(path, "overall", puff=4, bias=0.12)
    for x in (48, 92):
        art.tube(f"{x} 111 6, {x}.1 111 6", "gold", puff=3, bias=0.1)
        art.dots(f"{x} 111", "gold", 0)
    art.shape("60 120!, 78 118!, 80 134!, 61 134!", "patch", puff=5, bias=0.02)
    for x, y in [(63, 122), (68, 121), (73, 121), (77, 123), (62, 127), (78, 129)]:
        art.dots(f"{x} {y}, {x + 1} {y}", "patch", 3)


def head(art: Art):
    horn(art, "38 46 12, 26 40 10, 18 28 7, 20 14 2", bias=0.0)
    horn(art, "100 44 12, 112 37 10, 119 25 7, 116 11 2", bias=-0.08)
    for outline, bias in [("36 52!, 24 48, 14 50!, 22 60, 36 66!", 0.04), ("102 50!, 114 46, 125 47!, 116 58, 102 64!", -0.06)]:
        art.shape(outline, "demon", puff=4, bias=bias)
    skin = art.shape("34 52, 38 38, 52 30, 70 28, 88 31, 101 42, 105 58, 102 76, 94 90, 80 98, 60 99, 44 92, 35 76", "demon", puff=17, bias=0.06)
    for outline in ["42 53, 52 51, 62 56, 60 64, 48 65, 42 60", "75 55, 86 50, 97 52, 97 60, 89 64, 77 63"]:
        art.shift(art.area(outline) & skin, -2)
    for outline in ["40 69, 52 68, 54 76, 44 79", "88 68, 101 66, 100 76, 91 78", "58 90, 80 89, 76 95, 63 95"]:
        art.shift(art.area(outline) & skin, 1)
    # Brwi z ognia
    art.flame("40 54!, 42 46, 47 48, 50 42!, 55 47, 63 53!, 54 53", "lava", 1.1, base=1)
    art.flame("75 52!, 83 45, 86 38!, 91 44, 96 42!, 99 53!, 88 50", "lava", 1.1, base=1)
    # Duże, dobroduszne oczy
    for x, y in [(52, 60), (87, 58)]:
        art.tube(f"{x - 3} {y} 8, {x + 3} {y} 8", "eye", flat=3, outline=0)
        art.tube(f"{x + 1} {y} 6, {x + 1.1} {y} 6", "eye", flat=2, outline=None)
        art.tube(f"{x + 1} {y} 3, {x + 1.1} {y} 3", "eye", flat=0, outline=None)
        art.dots(f"{x} {y - 2}, {x - 1} {y - 2}", "eye", 4)
    # Nos jak kartofel
    art.tube("66 68 13, 75 68 13", "demon", puff=6, bias=0.14)
    art.dots("64 72, 65 72, 66 72, 75 72, 76 72, 77 72", "demon", 0)
    # Szeroki uśmiech z kłami do góry
    grin = art.shape("46 79!, 58 82, 72 83, 86 81, 97 76!, 93 87, 82 92, 62 93, 51 88", "tooth", flat=3, outline=0)
    art.put(art.area("46 79!, 60 88, 74 90, 88 87, 97 76!, 92 90, 72 95, 52 90") & grin, "tooth", 2)
    for x in range(52, 96, 6):
        art.line(f"{x} 80, {x + (x - 72) * 0.04} 93", "tooth", 1, grin)
    art.line("50 86, 72 88, 94 83", "tooth", 1, grin)
    art.shape("47 90!, 54 90!, 50 74!", "tooth", puff=2, bias=0.1)
    art.shape("89 88!, 96 86!, 95 71!", "tooth", puff=2, bias=0.1)
    art.crease("42 74, 43 80, 46 84", -1, skin)
    art.crease("101 72, 100 78, 97 82", -1, skin)
    for line in ["58 34, 56 40, 60 44", "82 33, 80 38"]:
        art.line(line, "lava", 3, skin)


def hat(art: Art):
    """Słomkowy kapelusik: o trzy numery za mały, przewiązany wstążką."""
    brim = art.shape("42 29, 56 33, 74 33, 92 27, 101 20, 92 20, 68 23, 48 23, 40 24", "straw", puff=4, bias=0.06)
    crown = art.shape("52 25!, 54 10, 62 5, 76 4, 84 8, 88 22!, 70 26", "straw", puff=7, bias=0.08)
    for mask, offset in ((brim, 0), (crown, 1)):
        art.shift(mask & ((art.xs + art.ys * 2 + offset) % 6 == 0), -1)
        art.shift(mask & ((art.xs - art.ys * 2 + offset) % 7 == 0), 1)
    art.shape("52 20!, 70 21, 87 17!, 88 22!, 70 26, 52 25!", "band", puff=3, bias=0.1)
    # Źdźbła sterczą z przypalonego ronda
    for line in ["40 26, 35 23", "42 29, 37 31", "99 21, 105 18", "97 24, 103 25", "60 6, 57 1", "80 6, 84 1"]:
        art.line(line, "straw", 3)
    art.flame("92 20!, 91 14, 95 9!, 97 13, 101 7!, 103 15, 100 21!", "lava", 1.2, base=1)
    # Kwiatek za wstążką
    for dx, dy in [(0, -4), (4, -1), (3, 4), (-3, 4), (-4, -1)]:
        art.tube(f"{60 + dx} {19 + dy} 5, {60.1 + dx} {19 + dy} 5", "flower", puff=2.4, bias=0.16)
    art.tube("60 19 4, 60.1 19 4", "straw", puff=2, bias=0.2)


def shears(art: Art):
    """Rozwarte nożyce do żywopłotu z rozżarzonymi ostrzami."""
    for blade, edge in [("112 92!, 108 76, 104 52, 110 36!, 117 58, 121 88!", "106 52, 111 40"), ("116 92!, 124 76, 136 58, 143 50!, 138 72, 126 96!", "134 62, 141 54")]:
        mask = art.shape(blade, "steel", puff=5, bias=0.12)
        art.crease(edge, 1, mask)
    art.line("110 76, 107 54, 110 40", "lava", 3)
    art.line("111 76, 108 54, 110 42", "lava", 2)
    art.line("125 82, 136 64, 141 54", "lava", 3)
    for path in ["119 92 6, 128 108 6, 134 130 7", "114 92 6, 106 106 6, 102 130 7"]:
        art.tube(path, "wood", puff=3, bias=0.08)
    art.tube("117 91 8, 117.1 91 8", "gold", puff=4, bias=0.1)
    art.dots("117 91, 116 91, 118 91", "gold", 0)


def hands(art: Art):
    for x, y in [(104, 117), (131, 115)]:
        art.shape(f"{x - 11} {y}, {x - 7} {y - 9}, {x + 5} {y - 9}, {x + 10} {y}, {x + 7} {y + 12}, {x - 9} {y + 12}", "demon", puff=8, bias=0.06)
        for k in range(3):
            art.tube(f"{x - 8} {y - 5 + k * 7} 6.4, {x} {y - 6 + k * 7} 6.6, {x + 7} {y - 4 + k * 7} 5.4", "demon", puff=3.4, bias=0.14)
            art.tube(f"{x - 8} {y - 5 + k * 7} 3.4, {x - 10} {y - 4 + k * 7} 1.6", "horn", puff=2, bias=0.1)
    # Druga dłoń ostrożnie trzyma przypaloną różę
    art.tube("22 134 3, 24 116 3, 22 100 3", "hedge", puff=1.6)
    art.shape("24 112!, 31 106, 34 109!, 28 114", "hedge", puff=3, bias=0.1)
    rose = art.tube("22 96 16, 22.1 96 16", "flower", puff=6, bias=0.06)
    for line in ["16 94, 20 90, 26 91", "18 99, 23 95, 28 97", "20 103, 26 102"]:
        art.crease(line, -1, rose)
    art.flame("18 88!, 18 82, 21 77!, 23 82, 26 79!, 27 88!", "lava", 1.1, base=1)
    art.shape("10 128, 16 118, 28 117, 36 124, 36 136!, 10 136!", "demon", puff=7, bias=0.08)
    for path in ["16 124 6, 22 121 6, 27 123 5", "15 131 6, 23 128 6, 29 130 5"]:
        art.tube(path, "demon", puff=3, bias=0.14)


def sparks(art: Art):
    for x, y in [(30, 46), (20, 36), (40, 20), (110, 20), (128, 30), (6, 60), (98, 10), (134, 18), (30, 8), (46, 12), (120, 44), (10, 30)]:
        art.dots(f"{x} {y}, {x} {y + 1}", "lava", 3 + (x + y) % 2)
