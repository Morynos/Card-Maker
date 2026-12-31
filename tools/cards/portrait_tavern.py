"""Sukub Barowy: oparta o ladę, z kuflem piwa, w cieple świec."""

from pixel_art import Art
from portrait_parts import candle, horn, lantern, lock, plank

RAMPS = {
    "wall": "1a0f0a 2a1a10 3f2817 573a20 74502b 95703a b8934e",
    "wood": "1c0e08 351c0f 52301a 714726 936336 b5844c",
    "table": "2a130a 4a2612 6b3b1c 8c5429 aa6f38 c98e4e",
    "light": "8a4a14 cc8420 eeb038 fbd660 fff2a8 fffce4",
    "metal": "14100e 2e2824 4e4740 746c60 9c9484 c4bca8",
    "wax": "4a3420 a08a60 d4c090 f0e4bc",
    "night": "1c2438 2a3a58 40587c 5c7ca0",
    "crowd": "120b09 1d130f 2a1c15",
    "flag": "220c10 431820 5e222a 74303a",
    "skin": "4a1d20 8c4238 bc6c54 dc926e f0b38a fbcfa6 ffe6c6",
    "blush": "bc5a4e e0806a ee9a80",
    "lip": "7a2a30 b84a48 d86a60 f09a88",
    "hair": "0e090e 1c141b 2d222a 43343c 604c52 85686a",
    "horn": "1a0b10 341a22 512c35 70424a 935f62",
    "cloth": "3a2c1c 7c6a4c ab9870 d2c298 ece0bc faf4dc",
    "vest": "181408 2e2812 47401e 60562c 7c7040",
    "bead": "2a140a 6e3a14 b0701e e4ac44 ffe08a",
    "beer": "8a6a34 d8c484 f2e6b8 fffbe4",
    "eye": "120809 3a1f1c 6b4236 a07a62 fff8ec e0ccb8 ffffff",
}

EYE_NEAR = """
kk............
.kkkkkk.......
..kkkkkkkkk...
...kwoookkkkk.
....wobokwwkk.
.....wwwwWk...
......ssss....
"""

EYE_FAR = """
.....kkkkk
.kkkkkkkkkk
kkoookwwk..
.wobowwk...
..wwwWk....
...sss.....
"""

INK = {"k": ("eye", 0), "o": ("eye", 1), "b": ("eye", 2), "w": ("eye", 4), "W": ("eye", 5), "s": ("skin", 2)}


def draw(art: Art):
    background(art)
    # Ogon z grotem
    art.tube("30 128 5, 14 122 5, 8 110 4, 12 100 3.5, 20 95 3", "horn", puff=2.5)
    art.shape("18 98!, 21 86!, 28 82!, 27 92!, 32 96!, 23 98", "horn", puff=3, bias=0.1)
    hair_back(art)
    body(art)
    face(art)
    hair_front(art)
    counter(art)
    arms(art)
    mug(art)


def background(art: Art):
    light = art.glow(9, 22, 60, 60) + art.glow(118, 33, 44, 44) * 0.8 + art.glow(104, 48, 24, 24) * 0.4
    art.field(0.16 + light * 0.62 + (art.noise(8, 6) - 0.5) * 0.12, "wall")
    # Strop
    plank(art, "0 0!, 144 0!, 144 6!, 60 10!, 0 8!", "0 1, 144 1", "0 7, 144 5", 4, bias=-0.15)
    plank(art, "0 12!, 60 9!, 60 12!, 0 16!", "0 13, 60 10", "0 15, 60 11", 2, bias=-0.1)
    # Chorągiew
    flag = art.shape("22 20!, 38 27, 48 30!, 48 56!, 40 48, 30 50!, 24 44!", "flag", puff=6, bias=-0.05)
    art.crease("30 26, 32 46", -1, flag)
    # Beczki
    for x, y, r in [(26, 64, 9), (16, 44, 11), (10, 68, 11)]:
        barrel(art, x, y, r)
    plank(art, "0 80!, 40 80!, 40 85!, 0 86!", "0 81, 40 81", "0 85, 40 84", 3)
    art.put((art.ys > 85) & (art.xs < 44), "wall", 1)
    for x in (6, 16, 26, 36):
        art.line(f"{x} 86, {x} 131", "wall", 0)
    # Dalsza sala: goście, świeca, okno
    window = art.shape("134 36!, 144 36!, 144 62!, 134 62!", "metal", flat=1)
    art.field(0.9 - (art.ys - 36) / 40, "night", window)
    art.line("139 36, 139 62", "metal", 0)
    art.line("134 49, 143 49", "metal", 0)
    for x, y, r in [(98, 66, 6), (134, 68, 7), (108, 70, 5), (143, 74, 6)]:
        art.shape(f"{x - r} {y}, {x} {y - r - 1}, {x + r} {y}, {x + r + 5} {y + 24}!, {x - r - 5} {y + 24}!", "crowd", puff=6)
    art.flame("104.5 43!, 106 47, 104.5 49, 103 47", "light", 0.8, base=2)
    plank(art, "115 8!, 125 8!, 125 104!, 115 104!", "116 8, 116 104", "124 8, 124 104", 5, bias=0.02)
    plank(art, "125 16!, 136 0!, 142 0!, 125 26!", "126 18, 137 1", "126 24, 141 1", 3)
    plank(art, "115 16!, 104 0!, 98 0!, 115 26!", "114 18, 103 1", "114 24, 99 1", 3)
    art.shape("114 42!, 124 42!, 121 48!, 117 48!", "metal", puff=2)
    candle(art, 118, 42, 6)
    lantern(art, 9, 18, 11)
    art.line("9 0, 9 12", "metal", 2)
    art.dots("4 34, 22 14, 26 34, 128 30, 110 24, 100 36", "light", 3)


def barrel(art: Art, x: int, y: int, r: int):
    side = art.shape(f"{x - r - 9} {y - r + 3}, {x - 4} {y - r}!, {x - 4} {y + r}!, {x - r - 9} {y + r - 3}", "wood", puff=7, bias=-0.12)
    for hoop in (x - r - 5, x - r + 2):
        art.line(f"{hoop} {y - r + 1}, {hoop - 2} {y}, {hoop} {y + r - 1}", "metal", 3, side)
    art.shape(f"{x - r} {y}, {x - r * 0.7} {y - r * 0.7}, {x} {y - r}, {x + r * 0.7} {y - r * 0.7}, {x + r} {y}, "
              f"{x + r * 0.7} {y + r * 0.7}, {x} {y + r}, {x - r * 0.7} {y + r * 0.7}", "metal", puff=2, bias=-0.1)
    q = r - 2
    lid = art.shape(f"{x - q} {y}, {x - q * 0.7} {y - q * 0.7}, {x} {y - q}, {x + q * 0.7} {y - q * 0.7}, {x + q} {y}, "
                    f"{x + q * 0.7} {y + q * 0.7}, {x} {y + q}, {x - q * 0.7} {y + q * 0.7}", "wood", puff=q, light=(-0.4, -0.5), bias=-0.05)
    for board in range(x - q + 3, x + q, 4):
        art.crease(f"{board} {y - q}, {board} {y + q}", -1, lid)
    art.dots(f"{x + 1} {y + 4}, {x + 1} {y + 5}, {x + 2} {y + 4}", "metal", 5)


def hair_back(art: Art):
    art.shape("46 14, 40 28, 42 46, 48 62, 60 68, 86 62, 94 46, 92 24, 78 10, 60 6", "hair", puff=10, bias=-0.2)
    # Upięty kok i niesforne kosmyki
    for path in ["48 14 10, 54 6 9, 64 7 6, 68 12 3", "52 12 8, 46 6 5, 42 9 1", "62 8 6, 67 3 3, 64 1 1", "56 6 5, 56 2 3, 59 0 1",
                 "46 18 8, 40 18 5, 38 23 2, 40 26 1", "44 26 8, 37 28 5, 34 24 1", "44 32 9, 37 36 6, 35 43 3, 38 47 1",
                 "46 38 8, 41 45 5, 42 52 3, 38 53 1", "48 48 7, 45 55 4, 46 61 1", "92 36 6, 97 42 4, 96 48 1", "90 46 6, 94 52 3, 98 51 1", "88 54 5, 91 60 2, 90 64 1"]:
        lock(art, path)


def body(art: Art):
    # Szyja i ramiona
    neck = art.shape("54 52!, 53 62, 44 66, 40 90, 80 90, 82 72, 72 68, 72 58!", "skin", puff=12, bias=0.0)
    art.shift(art.area("56 58!, 66 66, 72 64!, 72 72, 64 74, 56 68") & neck, -1)
    art.line("48 74, 54 76, 58 79", "skin", 2, neck)
    art.line("70 74, 67 76, 65 79", "skin", 2, neck)
    art.shape("22 84, 21 74, 26 66, 34 63, 42 66, 45 78, 43 94, 24 96", "skin", puff=11, bias=0.05)
    art.dots("28 71, 29 71, 28 72", "skin", 6)
    # Lniana bluzka pod gorsetem
    blouse = art.shape("44 80!, 50 86, 58 89, 66 88, 73 82!, 80 90, 84 112, 80 132!, 40 132!, 40 100", "cloth", puff=9)
    for fold in ["50 87, 51 94", "56 90, 56 97", "62 90, 62 98", "68 88, 68 96", "73 84, 73 92"]:
        art.crease(fold, -1, blouse)
    vest = art.shape("44 90!, 50 95, 60 98, 70 95, 76 88!, 81 100, 79 116, 74 132!, 42 132!, 42 108", "vest", puff=11, bias=0.0)
    for seam in ["50 96, 50 114, 53 130", "71 96, 72 112, 69 130"]:
        art.crease(seam, -1, vest)
    art.line("44 91, 50 96, 60 99, 70 96, 76 89", "vest", 4, vest)
    # Szelki i sznurowanie
    art.tube("33 62 6, 41 66 6, 45 78 6, 46 92 5", "vest", puff=2.5, bias=0.1)
    art.tube("71 68 4, 75 78 5, 77 90 5", "vest", puff=2.5, bias=0.05)
    for y in (102, 108, 114):
        art.line(f"57 {y}, 65 {y + 5}", "wood", 4, vest)
        art.line(f"65 {y}, 57 {y + 5}", "wood", 3, vest)
        art.dots(f"56 {y}, 66 {y}", "metal", 5)
    # Korale
    for i, bead in enumerate(["49 62", "49 66", "50 70", "52 74", "54 77", "57 80", "64 80", "66 77", "68 73", "69 69"]):
        x, y = map(int, bead.split())
        art.shape(f"{x - 1} {y - 1}!, {x + 1} {y - 1}!, {x + 1} {y + 1}!, {x - 1} {y + 1}!", "bead", flat=2 + i % 2)
        art.dots(f"{x - 1} {y - 1}", "bead", 4)
    art.shape("58 82, 60 79, 63 82, 60 85", "bead", puff=2, bias=0.1)


def face(art: Art):
    skin = art.shape("58 40, 57 50, 59 57, 63 62, 69 66.5, 73 66, 79 61, 84 55, 87 47, 89 40, 88 30, 82 24, 74 24, 66 32", "skin", flat=4)
    art.shift(art.area("54 36!, 60 38, 60 50, 62 58, 70 68!, 54 66!") & skin, -1)
    art.shift(art.area("58 38!, 70 26, 76 22!, 90 24!, 90 34!, 84 28, 76 28, 68 36, 60 41!") & skin, -1)
    art.shift(art.area("73 29, 82 30, 83 36, 76 40, 71 35") & skin, 1)
    art.shift(art.area("64 53, 70 54, 70 60, 66 58") & skin, 1)
    # Rumieniec rozbity rastrem
    for cheek in ["60 45, 68 46, 71 49, 66 53, 60 51", "80 48, 86 48, 85 53, 81 53"]:
        area = art.area(cheek) & skin
        art.put(area, "blush", 2)
        art.put(area & ((art.xs + art.ys) % 2 == 0) & (art.ys < 51), "blush", 1)
    for brow in ["62 38, 68 34, 75 38", "63 37, 68 35, 74 38", "81 41, 85 39, 89 40", "82 41, 85 40, 88 40"]:
        art.line(brow, "hair", 0)
    # Ciężkie, przymknięte powieki
    art.line("63 40, 67 39, 72 42", "skin", 2)
    art.line("80 44, 84 42, 87 44", "skin", 2)
    art.stamp(EYE_NEAR, 60, 40, INK)
    art.stamp(EYE_FAR, 79, 44, INK)
    # Nos
    art.crease("78 44, 78 49, 78 53", -1, skin)
    art.line("73 54, 75 54", "skin", 1)
    art.dots("74 53, 77 55, 78 54, 76 55", "skin", 2)
    art.dots("76 51, 76 52", "skin", 6)
    # Uśmiech półgębkiem
    art.shape("69 58!, 73 58.5, 78 59!, 75 60, 71 60", "lip", flat=1, outline=None)
    art.shape("69 60!, 73 60, 77 60!, 75 63, 71 63", "lip", flat=2, outline=None)
    art.line("66 55, 68 58, 73 60, 78 59", "lip", 0)
    art.dots("72 61, 73 61", "lip", 3)
    art.line("71 64, 74 64", "skin", 3)
    ear = art.shape("45 34!, 50 37, 53 41, 52 45, 50 48!, 47 41", "skin", puff=4, bias=0.0)
    art.crease("48 37, 50 41, 50 45", -2, ear)


def hair_front(art: Art):
    crown = art.shape("80 24!, 76 24, 72 30, 66 35, 60 38, 56 40!, 53 38, 48 34, 46 24, 54 14, 68 10, 82 12, 88 18", "hair", puff=8, bias=-0.02)
    art.strands("76 13, 62 16, 52 26, 50 34", "80 21, 72 26, 64 33, 56 38", 8, [1, -1, 0], crown)
    art.crease("74 20, 66 24, 60 30", 1, crown)
    right = art.shape("80 24!, 84 23, 88 28, 89 36, 91 48, 95 52!, 96 38, 94 26, 88 16, 80 12", "hair", puff=7, bias=-0.02)
    art.strands("84 14, 90 28, 92 46", "86 20, 91 32, 91 46", 3, [1, -1], right)
    art.line("81 13, 80 18, 80 24", "hair", 0)
    for path in ["57 38 6, 56 48 5, 57 58 4, 55 66 3, 58 73 1", "60 36 4, 59 46 3, 60 52 1.5, 62 53 1", "88 28 5, 89 38 3, 86 42 1", "72 26 4, 70 32 2, 66 35 1"]:
        lock(art, path)
    horn(art, "59 23 11, 56 18 9, 58 11 5.5, 58 5 1.5", every=3, bias=0.0)
    horn(art, "95 25 7, 96 20 7, 93 14 4, 93 9 1", every=3, bias=0.0)


def counter(art: Art):
    top = art.shape("0 126!, 60 119!, 144 110!, 144 132!, 0 132!", "table", puff=5, light=(0, -0.7), bias=0.08)
    art.strands("0 128, 60 121, 144 112", "0 140, 60 134, 144 128", 7, [-1, 1, -1, 0], top)
    for wet in ["70 130, 78 129", "96 128, 104 127", "134 122, 138 121"]:
        art.line(wet, "cloth", 4, top)


def arms(art: Art):
    # Ręka podpierająca policzek
    sleeve = art.shape("78 88, 86 83, 91 88, 92 104, 86 117, 80 110, 77 100", "cloth", puff=7, bias=-0.1)
    for fold in ["82 88, 80 100, 84 112", "88 88, 87 102"]:
        art.crease(fold, -1, sleeve)
    art.shape("91 122!, 92 104, 92 86, 93 74, 99 71, 101 82, 104 100, 106 118!", "skin", puff=7, bias=0.08)
    hand = art.shape("76 66, 82 60, 88 58, 95 64, 101 72, 99 78, 92 76, 85 72, 79 74", "skin", puff=7, bias=0.05)
    for finger in ["86 62 4.5, 80 64 4, 76 69 3, 75 73 1.5", "88 64 4.5, 82 68 4, 79 73 3, 79 76 1.5", "90 67 4.5, 85 71 4, 83 75 2.5, 84 76 1.5"]:
        art.tube(finger, "skin", puff=2.4, bias=0.08)
    # Ręka na ladzie
    sleeve = art.shape("18 90!, 26 92, 40 89!, 45 100, 49 114, 57 118!, 52 128, 50 132!, 28 132!, 24 114", "cloth", puff=11, bias=0.02)
    for fold in ["28 94, 30 106, 36 118", "38 92, 40 104, 46 114", "26 104, 32 122, 34 131", "36 122, 44 120, 54 118", "40 128, 46 124"]:
        art.crease(fold, -1, sleeve)
    art.line("18 90, 26 92, 40 89", "cloth", 1, None)
    for fold in ["30 98, 33 110", "42 98, 44 108"]:
        art.crease(fold, 1, sleeve)
    art.shape("52 120!, 70 119, 84 116, 96 110, 104 112, 104 124, 92 127, 74 131, 52 132!", "skin", puff=7, bias=0.05)


def mug(art: Art):
    body_ = art.shape("108 98!, 128 98!, 131 131!, 106 131!", "wood", puff=10, light=(-0.7, -0.2), bias=0.12)
    for x in (112, 117, 122, 126):
        art.crease(f"{x} 98, {x + (x - 118) * 0.1} 131", -2, body_)
    for y in (104, 125):
        band = art.shape(f"107 {y}!, 129.5 {y}!, 130 {y + 4}!, 106.5 {y + 4}!", "metal", puff=9, light=(-0.7, -0.1), bias=0.15)
        art.crease(f"107 {y + 3}, 130 {y + 3}", -1, band)
    art.tube("108 103 4, 101 105 4, 99 112 4, 101 122 4, 107 125 4", "wood", puff=2, bias=0.1)
    # Piana
    art.shape("106 99, 107 94, 112 95, 116 92, 121 94, 125 92, 130 96, 130 100, 127 101, 128 108, 126 113, 124 108, 124 101, 116 102", "beer", puff=5, bias=0.2)
    art.dots("111 97, 114 95, 118 96, 122 97, 126 96, 120 99, 115 99", "beer", 1)
    art.dots("124 88, 126 90, 110 90, 128 87", "beer", 3)
    for finger in ["94 111 5, 101 104 4, 103 99 2", "96 114 6, 103 111 5.5, 107 111 4.5", "95 118 6, 103 116 5.5, 107 116 4.5", "94 122 6, 102 121 5.5, 106 120.5 4.5"]:
        art.tube(finger, "skin", puff=2.8, bias=0.08)
