"""Wiedźma Mrozu: zgarbiona starucha w oszronionym kapeluszu ściska kostur z lodowym kryształem."""

from frost_parts import flakes, gem, icicles, snow, star, strokes, tufts, wisp
from pixel_art import Art
from portrait_parts import lock

RAMPS = {
    "sky": "141e30 1c2a40 283a54 364c68 48627e 5e7c96 7c9ab0",
    "tree": "0c121c 141e2c 20303e 34485a 50687c",
    "wood": "140e10 2a1e1c 443028 644834 866448 aa886a",
    "snow": "3c5674 6484a2 92aec6 bcd0e0 dce8f0 ffffff",
    "skin": "2a1420 5a3440 8c5c5c b88878 d8b098 ecd0b8 fae8d8",
    "hair": "2a2c38 50545f 80858e acb0b6 d0d3d6 eceeee ffffff",
    "hat": "0a0c14 181a28 26283a 383a50 50526a 707490",
    "band": "1a100c 3a281c 5c4430 7e6244 a08462",
    "robe": "0a0a14 161726 232438 34344e 484866 666888",
    "scarf": "120c1a 241a30 382a48 4e3e60 6a587c",
    "fur": "1c120e 3e2c22 624a38 88694e ac8c6a d0b690",
    "ice": "0e3c5c 1e7098 3ca8c8 7adce8 b8f6f6 f2ffff",
    "glow": "123850 1c5670 2e7c94 48a4b4 74ccd0 a8eeec",
    "bone": "2c2018 7c6850 b8a484 e4d8bc",
    "eye": "120a14 3c1e30 2c7cb4 6cd4f0 e8f4f4",
}

EYE_NEAR = """
kkkk......
pkkkkkk...
.pwbykkkk.
.ppwbbwkk.
..pppppp..
"""

EYE_FAR = """
.......kkk
...kkkkkkp
.kkkbywkp.
.kkwbbwpp.
..pppppp..
"""

INK = {"k": ("eye", 0), "p": ("eye", 1), "b": ("eye", 2), "y": ("eye", 3), "w": ("eye", 4)}


def draw(art: Art):
    background(art)
    robe(art)
    art.shape("25 51!, 38 46, 60 38, 90 40, 118 52!, 108 58, 92 60, 70 56, 44 58, 40 61!, 32 58", "hat", flat=1)
    hair_back(art)
    face(art)
    hair_front(art)
    hat(art)
    staff(art)
    hands(art)
    for text in ["22 36 2, 30 30 4, 29 22 4, 32 16 3, 42 14 2", "2 44 3, 1 56 3, 8 66 4, 20 69 3, 29 74 3, 30 82 2, 26 88 1"]:
        wisp(art, text)
    for x, y in [(24, 28), (5, 62), (30, 39), (28, 78)]:
        art.dots(f"{x} {y}, {x - 1} {y}, {x + 1} {y}, {x} {y - 1}, {x} {y + 1}", "ice", 4)
    flakes(art, 31, 40, avoid=art.area("48 42!, 86 42!, 86 86!, 52 86!"))


def background(art: Art):
    art.field(0.2 + art.ys / 200 + art.glow(60, 30, 90, 60) * 0.18 + (art.noise(6, 9, (3, 0.8)) - 0.5) * 0.3, "sky")
    # Dalekie świerki i pnie
    for x, base, h in [(44, 76, 34), (34, 76, 26), (102, 74, 44), (94, 74, 30)]:
        art.shape(f"{x} {base - h}!, {x + 4} {base - h * 0.5}, {x + 9} {base}!, {x - 9} {base}!, {x - 4} {base - h * 0.5}", "sky", flat=2, outline=None)
    for line in ["-2 100 14, 2 60 11, 0 20 9, 4 -4 8", "26 80 5, 27 40 4, 25 -4 4"]:
        mask = art.tube(line, "tree", puff=5, bias=-0.1)
        strokes(art, mask, lambda x, y: (0.1, 1), 12, 9, 3)
    for branch in ["0 14 5, 12 8 4, 26 4 3, 44 6 1", "24 5 3, 34 10 2, 42 17 1", "14 7 3, 22 -2 2", "112 4 1, 124 -2 2", "138 -2 3, 140 6 2, 134 12 1"]:
        art.tube(branch, "tree", puff=2)
    for line in ["6 9, 14 5, 22 2", "28 3, 36 3, 44 5"]:
        art.line(line, "snow", 3)
    icicles(art, "19 5 9 3, 22 4 7 2, 16 6 5 2, 137 4 7 3", "glow")
    # Śnieżna polana i krzaki
    snow(art, "0 84!, 20 79, 50 77, 100 76, 144 80!, 144 134!, 0 134!", bias=-0.08, puff=14)
    for twig in ["4 112, 3 102, 6 95", "3 104, 0 98", "4 106, 8 100", "10 110, 2 104"]:
        art.line(twig, "tree", 1)
    hut(art)


def hut(art: Art):
    wall = art.shape("118 48!, 144 48!, 144 82!, 117 82!", "wood", flat=1)
    for y in range(52, 82, 5):
        art.line(f"118 {y}, 144 {y}", "wood", 3, wall)
        art.line(f"118 {y + 1}, 144 {y + 1}", "wood", 2, wall)
    gable = art.shape("105 50!, 121 15!, 144 40!, 144 50!", "wood", puff=12, bias=-0.15)
    for x in range(108, 144, 5):
        art.line(f"{x} 20, {x} 50", "wood", 1, gable)
    art.shape("124 33!, 132 33!, 132 42!, 124 42!", "hat", flat=0, outline=None)
    for plank in ["122 32 2, 134 31 2", "123 44 3, 134 43 3"]:
        art.tube(plank, "wood", puff=2, bias=0.1)
    art.shape("121 60!, 133 60!, 133 82!, 121 82!", "wood", puff=3, bias=-0.1)
    for x in (124, 127, 130):
        art.line(f"{x} 61, {x} 82", "wood", 1)
    snow(art, "103 50!, 112 30, 119 12!, 124 12, 118 24, 109 48!", puff=3)
    snow(art, "118 13!, 124 9, 132 12, 140 18, 144 24!, 144 46!, 139 38, 134 26, 127 17", puff=4)
    snow(art, "117 54!, 122 50, 132 50, 139 52, 136 59!, 118 59!", puff=3)
    icicles(art, "119 58 5 2, 126 58 4 2, 133 58 6 2, 141 42 11 3, 137 34 8 2, 112 34 7 2, 115 27 7 2, 123 43 4 2", "glow")


def robe(art: Art):
    """Garb pod płaszczem sięga wyżej niż ramię: wiedźma wisi na kosturze."""
    hump = art.shape("84 92!, 94 78, 103 66, 112 61, 121 66, 129 78, 138 94, 146 116, 146 134!, 80 134!", "scarf", puff=14, bias=-0.06)
    for line in ["106 66, 100 78, 96 90", "112 64, 110 74, 104 84", "118 67, 120 76, 122 84"]:
        art.crease(line, -1, hump)
    body = art.shape("50 116!, 54 102, 66 94, 86 92, 104 96, 116 104, 122 134!, 46 134!", "robe", puff=14, bias=-0.04)
    for line in ["64 100, 62 116, 66 134", "84 100, 88 116, 86 134", "70 108, 72 134", "98 100, 104 118, 102 134"]:
        art.crease(line, -1, body)
        art.crease(", ".join(f"{float(x) + 1.5} {y}" for x, y in (p.split() for p in line.split(","))), 1, body)
    sleeve = art.shape("106 92!, 124 90, 136 98, 146 118, 146 134!, 102 134!, 100 112", "robe", puff=14, bias=0.06)
    for line in ["118 96, 122 112, 120 126", "130 98, 136 114, 138 130"]:
        art.crease(line, -1, sleeve)
    # Postrzępiona łata, szwy i szron
    art.shape("104 102!, 112 100!, 116 112!, 113 120!, 109 115!, 106 119!, 102 112!", "band", puff=5, bias=-0.06)
    art.shape("118 108!, 121 112!, 120 118!, 117 113!", "robe", flat=0, outline=None)
    for y in (101, 105, 109):
        art.line(f"102 {y}, 106 {y - 1}", "bone", 1)
    snow(art, "108 116!, 112 112, 118 117, 124 114, 128 120!, 118 121", puff=2, bias=0.05)
    icicles(art, "111 119 9 3, 116 120 14 4, 121 119 7 3, 128 119 12 3")
    # Futro na ramieniu
    fur = art.shape("92 96!, 98 86, 108 79, 120 78, 132 84, 142 98!, 130 94, 118 90, 106 92", "fur", puff=7, bias=0.02)
    tufts(art, "92 95, 100 92, 108 91", "fur", 9, (-0.3, 1), bias=0.04, seed=3, width=5)
    tufts(art, "110 90, 120 90, 132 94, 141 100", "fur", 11, (0.35, 1), bias=-0.02, seed=4, width=5)
    tufts(art, "96 88, 106 80, 120 78, 132 85", "fur", 5, (0.2, -1), bias=0.12, seed=5, width=4)
    strokes(art, fur, lambda x, y: ((x - 112) / 30, 1), 30, 6, 6)
    snow(art, "108 80!, 112 76, 118 76, 124 80!, 118 83, 113 82", puff=2)
    # Rzemień z amuletami
    art.line("110 92, 116 98, 124 98, 128 92", "bone", 1)
    gem(art, "112 99, 117 98, 119 103, 116 106, 112 104", "115 101", "ice", bias=-0.05)
    art.shape("124 99!, 128 100, 127 107!, 124 105", "fur", puff=2, bias=0.1)
    # Szal i naszyjnik z kłów
    scarf = art.shape("66 88, 74 86, 88 84, 95 90, 92 100, 80 106, 70 102, 65 96", "scarf", puff=8, bias=0.05)
    for line in ["67 92, 76 97, 92 90", "68 97, 78 102, 91 96"]:
        art.crease(line, -2, scarf)
    art.line("69 104, 74 110, 80 105", "bone", 1)
    for x, y, h in [(70, 107, 7), (79, 107, 7)]:
        art.shape(f"{x - 1.5} {y}!, {x + 2} {y}!, {x + 0.3} {y + h}!", "bone", flat=3)
    gem(art, "72 111, 76 111, 77 117, 74 126, 71 117", "74 116", "ice")


def hair_back(art: Art):
    for text in ["92 58 9, 97 72 9, 94 86 7, 96 98 2", "96 58 7, 103 68 6, 104 80 3, 99 86 1", "98 56 5, 108 62 3, 117 63 1", "98 60 4, 110 68 2, 112 74 1"]:
        lock(art, text, bias=-0.16)
    lock(art, "53 46 7, 52 60 7, 55 76 7, 60 90 5", bias=-0.16)


def face(art: Art):
    neck = art.shape("72 70!, 84 62!, 88 80, 86 92!, 74 90!", "skin", puff=6, bias=-0.22)
    for line in ["80 74, 79 88", "84 72, 84 88"]:
        art.crease(line, -1, neck)
    ear = art.shape("86 54!, 90 48, 93 51, 92 59, 87 64!", "skin", puff=3, bias=-0.06)
    art.crease("90 51, 89 58", -2, ear)
    skin = art.shape("50 46!, 62 40, 76 40, 85 48, 86 58, 84 68, 79 75, 72 82, 64 84, 59 81, 58 75, 59 70, 54 66, 51 58", "skin", puff=11, bias=0.08, light=(-0.6, -0.55))
    # Zapadnięte policzki i oczodoły, wystająca kość
    for outline in ["75 66, 81 62, 84 68, 79 75, 74 76", "62 56, 72 51, 78 55, 74 61, 66 60", "50 54, 57 55, 58 61, 53 61", "67 62, 70 66, 72 73, 69 73"]:
        art.shift(art.area(outline) & skin, -1)
    for outline in ["74 59, 81 57, 82 61, 76 63", "54 62, 58 63, 58 67, 55 66"]:
        art.shift(art.area(outline) & skin, 1)
    for line in ["56 46, 64 45, 72 46", "57 49, 63 48, 70 47", "75 46, 80 50", "60 51, 61 54", "63 50, 62 54"]:
        art.crease(line, -2, skin)
    for line in ["78 53, 83 51", "78 55, 83 55", "66 62, 71 63, 75 61"]:
        art.crease(line, -1, skin)
    for line in ["67 63, 71 67, 73 74", "78 63, 78 69, 75 75"]:
        art.crease(line, -2, skin)
    art.stamp(EYE_NEAR, 50, 54, INK)
    art.stamp(EYE_FAR, 65, 52, INK)
    for brow in ["49 50 2, 53 52 3, 58 55 2", "62 55 2, 67 51 3, 75 49 2"]:
        art.tube(brow, "hair", puff=1.5, bias=0.25, outline=1)
    # Haczykowaty nos
    nose = art.shape("58 54!, 62 55!, 64 60, 68 63, 68 67, 64 68, 62 73!, 58 72, 55 66, 57 60", "skin", puff=4, bias=0.2, outline=0)
    art.put(art.area("57 52!, 63 52!, 63 57!, 57 57!") & (art.ramp == art.names.index("skin")) & (art.level == 0), "skin", 3)
    art.shift(art.area("58 68!, 63 67!, 62 74!, 57 73!") & nose, -1)
    art.line("59 57, 57 63, 58 69", "skin", 6, nose)
    art.dots("65 66, 66 66", "skin", 0)
    # Skrzywione usta i wysunięta broda z brodawką
    chin = art.shape("59 78, 64 76, 69 78, 70 82, 65 84, 60 83", "skin", puff=4, bias=0.2, outline=None)
    art.line("63 79, 65 80, 67 79", "skin", 3, chin)
    art.line("58 77, 61 75, 66 75, 71 76, 74 79", "skin", 0)
    art.line("60 76, 66 76, 71 77", "skin", 1)
    for line in ["64 72, 64 74", "67 72, 68 74", "71 73, 71 75"]:
        art.line(line, "skin", 2)
    art.dots("76 70, 77 70, 76 69", "skin", 1)
    art.dots("76 68", "skin", 6)


def hair_front(art: Art):
    for text in [
        "49 45 5, 44 56 7, 43 70 7, 47 84 6, 49 96 3, 46 104 1", "46 66 5, 51 80 7, 56 94 6, 61 107 3, 60 118 1", "44 62 4, 42 74 3, 43 86 2, 40 92 1",
        "58 86 4, 63 98 4, 64 108 1", "84 44 7, 89 60 9, 88 76 9, 84 92 7, 88 106 4, 84 120 1", "90 66 6, 94 82 6, 92 98 4, 93 110 1", "82 70 4, 79 86 4, 80 100 2, 78 110 1",
    ]:
        lock(art, text, bias=0.08, puff=3.5)
    for line in ["53 43, 51 48, 48 53", "70 42, 71 47, 73 51", "74 41, 76 46, 75 50", "86 58, 82 68, 82 80", "44 58, 40 66, 41 74"]:
        art.line(line, "hair", 4)


def hat(art: Art):
    cone = art.shape("48 38!, 53 26, 61 12, 72 4, 84 0, 93 4, 102 10, 106 19, 108 28!, 102 22, 96 17, 91 20, 92 31, 95 42!", "hat", puff=14, bias=0.06)
    for line in ["86 3, 78 12, 74 24", "92 6, 88 14, 90 26", "66 10, 62 20, 60 28", "98 10, 102 16, 105 22", "74 6, 68 16, 68 26", "88 20, 84 28"]:
        art.crease(line, -1, cone)
    for line in ["82 3, 74 10, 71 22", "96 9, 100 13, 104 20"]:
        art.crease(line, 1, cone)
    # Cerowana dziura
    art.shape("74 18!, 79 17, 82 20!, 78 21", "hat", flat=0, outline=None)
    for line in ["75 16, 76 21", "78 15, 79 20", "82 18, 84 22", "84 20, 87 23"]:
        art.line(line, "bone", 1)
    band = art.shape("47 38!, 52 29!, 64 27, 78 28, 92 34!, 95 42!, 82 36, 66 33, 54 35", "band", puff=4, bias=0.06)
    art.crease("51 33, 64 30, 78 32, 92 38", -1, band)
    brim = art.shape("24 52!, 32 45, 46 37, 60 33, 76 34, 92 40, 106 45, 120 53!, 112 54, 104 52!, 102 55!, 92 50, 84 46, 76 43, 72 40!, 69 44!, 60 41, 48 44, 38 49, 32 52, 30 54!", "hat", puff=7, bias=0.1, light=(-0.4, -0.85))
    for line in ["36 46, 50 40, 62 37", "80 39, 94 45, 108 50", "56 36, 70 36, 84 40"]:
        art.crease(line, 1, brim)
    for outline in ["26 51!, 34 44, 46 37, 50 38, 42 43, 34 48", "54 22!, 60 12, 68 6, 74 6, 68 12, 66 17!, 62 15, 58 22", "50 30!, 56 25, 64 25, 68 28!, 58 29", "76 28!, 82 28, 90 33!, 84 33", "90 42!, 100 44, 110 49, 104 50, 96 47"]:
        snow(art, outline, puff=2.4)
    icicles(art, "31 52 13 3, 38 47 9 3, 34 51 7 2, 46 42 5 2, 97 50 12 3, 101 52 8 3, 94 48 6 2, 105 25 12 3, 107 26 8 2, 60 28 5 2, 82 32 8 3")


def staff(art: Art):
    for radius in (34, 24, 15):
        glow = art.glow(12, 34, radius, radius * 1.25) > art.dither * 0.55 + 0.05
        sky = np_isin(art, ("sky", "tree", "snow")) & glow
        art.put(sky, "glow", 1 if radius == 34 else 2 if radius == 24 else 4)
    wood = art.tube("21 134 7, 22 104 7, 21 86 6, 17 70 7, 15 58 9", "wood", puff=4, bias=0.05)
    for line in ["19 60, 17 72, 22 88", "15 64, 18 78, 21 92", "22 98, 21 116, 23 132"]:
        art.crease(line, -1, wood)
    art.tube("19 74 3, 22 64 4, 21 56 2", "wood", puff=2, bias=0.1)
    gem(art, "4 30, 10 14, 19 25, 21 35, 17 50, 13 56, 8 48, 4 39", "11 30", "ice", bias=0.16, contrast=0.3)
    gem(art, "10 15, 18 25, 14 29, 11 29", "13 24", "ice", bias=0.3, contrast=0.2)
    art.line("10 17, 11 29, 8 46", "ice", 5)
    for prong in ["13 62 6, 6 53 5, 2 44 4, 4 35 1", "15 60 5, 12 52 4, 13 44 3, 13 37 1", "17 60 6, 22 51 5, 24 43 4, 21 33 1"]:
        art.tube(prong, "wood", puff=2.5, bias=0.12)
    for outline in ["4 50!, 8 52, 10 57!, 6 55", "19 59!, 22 57, 22 62, 18 66!", "13 70!, 16 72, 15 78!"]:
        snow(art, outline, puff=2)
    icicles(art, "7 54 9 3, 14 75 9 3, 24 76 10 3")


def np_isin(art: Art, names):
    mask = art.ramp == -1
    for name in names:
        mask |= art.ramp == art.names.index(name)
    return mask


def hands(art: Art):
    sleeve = art.shape("40 110!, 47 105, 56 110, 62 122, 64 134!, 34 134!, 36 122", "robe", puff=8, bias=0.08)
    art.crease("50 110, 56 122, 56 134", -1, sleeve)
    snow(art, "40 110!, 44 105, 50 106, 50 110, 48 120!, 46 112", puff=2, bias=0.05)
    wrist = art.shape("27 92!, 34 94, 37 104, 45 112, 47 121, 43 127!, 36 120, 29 114!", "skin", puff=6, bias=0.04)
    for line in ["35 106, 42 114, 44 124", "32 108, 38 116"]:
        art.crease(line, -1, wrist)
    # Kościste palce z długimi paznokciami obejmują kostur
    for finger in ["31 94 5, 24 93 5, 16 93 5, 14 96 4", "31 101 5, 24 100 5, 15 100 5", "30 107 5, 24 106 5, 16 106 5", "29 112 4, 23 111 5, 17 111 4"]:
        art.tube(finger, "skin", puff=2.5, bias=0.1)
    for x, y in [(15, 91), (23, 90), (14, 98), (23, 98), (15, 104), (23, 104), (17, 109)]:
        art.dots(f"{x} {y}, {x + 1} {y}", "skin", 6)
    thumb = art.tube("35 98 6, 32 91 5, 26 92 4", "skin", puff=2.5, bias=0.14)
    for x, y in [(23, 94), (29, 102), (28, 108)]:
        art.dots(f"{x} {y}, {x - 1} {y}, {x - 2} {y + 1}", "bone", 2)
        art.dots(f"{x} {y - 1}", "bone", 3)
    lower = art.shape("20 124!, 30 120, 40 123, 50 130, 52 136!, 20 136!", "skin", puff=5, bias=0.08)
    for line in ["28 124, 40 130", "26 128, 36 133"]:
        art.crease(line, -1, lower)
    for finger in ["30 122 5, 22 122 5, 18 126 4", "30 128 5, 20 130 5"]:
        art.tube(finger, "skin", puff=2.5, bias=0.14)
    return thumb
