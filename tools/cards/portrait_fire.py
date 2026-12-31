"""Ognisty Sukub: płomienie w dłoniach, żarzące się włosy i rogi, iskry na ciemnym tle."""

from pixel_art import Art

RAMPS = {
    "back": "130c10 1c1214 281a19 38241e 4c3022 66401f",
    "skin": "3e0f1c 74202c 9c2f36 bd423e d65a48 e87a58 f8a676 ffd09c",
    "hair": "120b12 1f161d 2f242b 43343a 5e4a4b 806156",
    "burn": "2a0c10 5c1612 92260f c64414 ee751c ffab30 ffd966 fff3b0",
    "horn": "160e10 2a1c1c 42302d 5e4840 7d6353 9e8068",
    "wing": "120a10 22141c 351f28 4c2b30 663a38",
    "cloth": "1a080c 3a0e14 5e151a 84201e a83224 cc4e2c",
    "dark": "120b10 20151b 30212a 443039 5a424a",
    "gold": "2c180c 6a401a 9c6a28 cc9a3e f0cc6a fff0a8",
    "eye": "14080c 6a2008 c46a10 f8ae20 ffe870 fff6d8 d8c4b0",
}

EYE_NEAR = """
kk............
.kkkkkkkk.....
..kkkkkkkkk...
..kkwohkowwkk.
....wohyowWWk.
.....woowWWsk.
......sssss...
"""

EYE_FAR = """
....kkkkkk.
.kkkkkkkkkk
kkohkowwkk.
.sohyowWk..
..swoowWs..
...ssss....
"""

INK = {
    "k": ("eye", 0), "o": ("eye", 2), "h": ("eye", 3), "y": ("eye", 4), "w": ("eye", 5), "W": ("eye", 6),
    "s": ("skin", 2),
}


def draw(art: Art):
    glow = art.glow(122, 92, 62, 70) * 0.75 + art.glow(4, 78, 46, 60) * 0.55
    art.field(0.2 + glow * 0.75 + (art.noise(3, 7) - 0.5) * 0.35, "back")

    # Skrzydła w cieniu za plecami
    art.shape("99 72!, 106 74, 114 84, 124 100, 131 132!, 104 132!, 101 98", "wing", puff=9, bias=-0.15)
    art.tube("100 72 1.5, 104 80 4, 112 100 4, 118 132 3", "wing", bias=0.1)
    art.shape("0 92!, 14 97, 30 100!, 24 132!, 0 132!", "wing", puff=9, bias=-0.1)

    hair_back(art)
    body(art)
    face(art)
    hair_front(art)
    horns(art)
    hands(art)
    sparks(art)


def hair_back(art: Art):
    mass = art.shape("62 14, 48 20, 36 32, 26 46, 19 60, 21 78, 30 96, 48 100, 70 92, 92 94, 100 76, 100 50, 96 30, 84 17", "hair", puff=12, bias=-0.2)
    art.strands("52 22, 34 44, 24 62, 26 90", "66 20, 56 50, 52 74, 50 100", 15, [1, -1, 0, 1, -1], mass)
    art.strands("88 22, 94 44, 92 66, 88 92", "94 26, 100 48, 98 68, 98 86", 5, [1, -1], mass)
    # Kosmyki, które ku końcom przechodzą w ogień
    for lock in [
        "36 42 5, 24 50 5, 12 52 4, 7 58 2.5, 11 62 1",
        "32 52 7, 20 62 6, 9 68 5, 4 76 3.5, 9 83 1",
        "34 62 9, 24 74 8, 15 84 7, 8 92 4.5, 1 91 1",
        "38 70 10, 28 84 9, 21 96 7, 13 104 4, 6 102 1",
        "44 74 10, 36 88 9, 28 100 6, 22 110 3, 24 116 1",
        "92 64 7, 97 74 6, 95 84 5, 91 90 3, 98 92 1",
        "88 72 9, 86 84 8, 83 92 6, 88 100 4, 94 106 1",
    ]:
        burning_lock(art, lock)


def burning_lock(art: Art, path: str, cool=0.2):
    art.fade(path, "hair", "burn", cool, 0.75, puff=3.2, bias=-0.1)


def body(art: Art):
    skin = art.shape("58 72!, 60 84, 58 92, 80 92, 79 82, 80 74!", "skin", puff=8, bias=-0.3)
    art.shape("57 78!, 70 83, 80 78!, 80 84, 70 89, 60 86", "skin", puff=9, bias=-0.45, outline=None, clip=skin)
    # Ramiona
    art.shape("23 104, 26 92, 34 87, 43 88, 50 96, 52 108, 50 120, 24 122, 21 114", "skin", puff=15, bias=-0.04)
    art.dots("31 93, 32 93, 33 92, 31 94, 32 94", "skin", 7)
    art.shape("88 94, 96 96, 100 104, 101 116, 90 116", "skin", puff=8, bias=-0.05)
    # Gorset z wysokim kołnierzem
    corset = art.shape(
        "50 97!, 57 92, 62 94, 78 95, 86 94!, 96 104, 104 110, 109 120, 110 132!, 44 132!, 46 118", "cloth", puff=16, bias=-0.05
    )
    art.shape("50 97!, 58 101, 61 112, 60 132!, 44 132!, 46 118", "dark", puff=9, clip=corset)
    art.shape("58 80!, 65 85, 70 93, 70 102!, 62 101, 55 95", "dark", puff=7)
    art.shape("71 86!, 76 88, 82 92, 86 95!, 78 101, 71 102!", "cloth", puff=6, bias=-0.1)
    for trim in ["58 80, 65 85, 69 92, 69 101", "71 85, 71 101", "52 98, 60 101, 72 104, 86 99, 98 106, 108 117",
                 "60 101, 63 116, 63 132", "88 101, 88 116, 90 132"]:
        art.line(trim, "gold", 3)
        art.line(", ".join(f"{float(a) + 1} {b}" for a, b in (p.split() for p in trim.split(","))), "gold", 1, corset)
    # Haft na płótnie
    for scroll in ["67 110, 70 107, 73 110, 70 113, 68 118, 72 121", "84 108, 81 107, 79 111, 82 114, 83 119, 79 122",
                   "94 109, 97 112, 94 116, 97 121, 101 120", "75 116, 75 122, 73 127", "75 116, 78 126, 81 130"]:
        art.line(scroll, "gold", 2, corset)
    art.shape("76 97!, 81 103!, 76 110!, 71 103!", "gold", puff=3)
    art.shape("76 100!, 79 103!, 76 107!, 73 103!", "burn", puff=3, bias=0.15, outline=1)
    # Opaska na ramieniu
    band = art.shape("19 112!, 34 111, 52 104!, 55 113!, 38 121, 21 122!", "dark", puff=5)
    art.line("19 112, 34 111, 52 104", "gold", 3)
    art.line("21 121, 38 120, 54 113", "gold", 2)
    art.line("27 116, 30 114, 32 117, 35 115, 37 118, 41 113, 44 115", "gold", 2, band)
    art.shape("20 122!, 38 121, 47 117!, 46 132!, 14 132!", "cloth", puff=8, bias=-0.15)


def face(art: Art):
    skin = art.shape(
        "56 50, 55 61, 57 69, 62 76, 69 81, 74 81, 79 76, 84 70, 88 64, 88 58, 91 50, 90 42, 84 36, 74 36, 64 42", "skin", flat=4
    )
    # Cień włosów, policzka i szyi
    for shade in ["54 48!, 60 50, 58 58, 58 68, 64 76, 70 82!, 52 80!", "60 48!, 70 40, 74 36!, 90 36!, 92 52!, 86 42, 76 39, 66 47",
                  "80 58!, 82 66, 78 74, 80 76!, 90 64!, 90 56!"]:
        art.shift(art.area(shade) & skin, -1)
    art.shift(art.area("54 46!, 58 50, 56 60, 57 68, 52 70!") & skin, -1)
    art.shift(art.area("74 41, 82 41, 82 47, 76 50, 71 47") & skin, 1)
    art.shift(art.area("61 58, 68 60, 68 65, 62 64") & skin, 1)
    # Blask ognia na krawędzi żuchwy
    art.line("88 60, 88 64, 84 70, 79 76, 74 80, 71 81", "skin", 7, skin)
    art.line("87 60, 87 64, 83 70, 78 76", "skin", 6, skin)
    # Brwi, oczy
    for brow in ["60 48, 67 48, 75 52", "61 47, 67 47, 74 51", "67 49, 74 52"]:
        art.line(brow, "hair", 0)
    for brow in ["81 54, 84 52, 90 51", "82 52, 85 51, 90 50"]:
        art.line(brow, "hair", 0)
    art.stamp(EYE_NEAR, 59, 51, INK)
    art.stamp(EYE_FAR, 79, 54, INK)
    art.line("63 50, 68 50, 73 54", "skin", 2, skin)
    # Nos
    art.crease("79 56, 79 60, 79 65", -1, skin)
    art.line("77 58, 77 62", "skin", 5)
    art.dots("77 64, 76 64, 77 65", "skin", 7)
    art.line("73 67, 75 67", "skin", 1)
    art.dots("72 66, 78 68, 77 68", "skin", 2)
    art.line("79 65, 79 67", "skin", 2)
    # Uśmiech
    art.shape("67 70!, 72 70, 74 70.5, 78 71!, 77 73, 72 73", "skin", flat=2, outline=None)
    art.shape("68 72!, 73 73, 78 73!, 76 76, 72 76", "skin", flat=3, outline=None)
    art.line("65 69, 68 71, 73 73, 77 73, 80 71", "skin", 0)
    art.dots("71 74, 72 74, 73 74", "skin", 6)
    art.line("72 77, 75 77", "skin", 3)


def hair_front(art: Art):
    left = art.shape(
        "80 33!, 74 34, 70 40, 66 45, 60 48, 55 50, 55 60, 56 72, 53 82, 46 80, 42 66, 44 50, 40 44, 48 30, 58 22, 70 18, 82 24", "hair", puff=9, bias=-0.12
    )
    art.strands("76 26, 64 30, 54 40, 46 56, 48 78", "78 33, 70 38, 62 46, 54 52, 55 76", 9, [1, -1, 1, 0], left)
    art.crease("70 30, 62 36, 56 43", 2, left)
    art.crease("66 34, 60 40", 2, left)
    art.crease("72 33, 66 38, 58 45", 1, left)
    right = art.shape("80 33!, 85 34, 88 40, 90 48, 90 58, 91 70, 96 72, 100 60, 98 44, 92 28, 84 20, 74 20", "hair", puff=8, bias=-0.12)
    art.strands("80 24, 90 36, 94 52, 92 70", "84 22, 96 40, 99 56, 96 70", 5, [1, -1, 1], right)
    art.line("80 21, 80 27, 80 33", "hair", 0)
    # Luźne kosmyki na twarzy
    for wisp in ["89 44, 87 48, 84 50", "72 38, 69 43, 66 47", "56 56, 57 61, 60 65"]:
        art.line(wisp, "hair", 0)
    ear = art.shape("39 42!, 45 45, 50 51, 49 58, 47 60!, 43 53", "skin", puff=4, bias=-0.12)
    art.crease("42 46, 46 51, 47 57", -2, ear)
    art.crease("44 47, 48 52", -1, ear)
    burning_lock(art, "48 62 6, 45 74 8, 48 86 8, 57 94 7, 59 103 5, 53 109 2.5, 51 105 1", 0.3)
    burning_lock(art, "54 66 4, 53 78 5, 57 88 4, 63 96 2, 62 102 1", 0.35)
    burning_lock(art, "97 48 4, 100 58 4, 99 68 3, 92 73 1", 0.1)


def horns(art: Art):
    near = art.tube("59 30 15, 51 20 14, 42 17 11, 33 21 9, 26 17 7, 25 9 4, 29 2 1", "horn", puff=6, light=(-0.2, -0.95), bias=-0.12)
    far = art.tube("95 36 8, 98 27 10, 92 20 8, 87 15 5.5, 86 9 3, 89 5 1", "horn", puff=5, light=(-0.4, -0.8), bias=-0.12)
    for ring in ["52 32, 58 28, 65 22", "48 28, 53 21, 59 15", "44 25, 46 18, 50 12", "39 24, 40 17, 40 11", "35 26, 34 20, 32 16"]:
        art.crease(ring, -1, near)
    for ring in ["92 31, 98 31, 104 28", "93 26, 98 23, 102 20", "88 22, 92 18, 94 15"]:
        art.crease(ring, -1, far)
    # Pęknięcia z żarem i odblask od dołu
    for crack in ["47 16, 49 19, 56 20, 58 14", "50 20, 50 26, 48 30", "56 20, 58 26, 62 27", "54 30, 55 26, 58 26"]:
        art.line(crack, "burn", 5, near)
    art.dots("49 19, 50 20, 56 20, 58 26, 57 26", "burn", 7)
    art.line("22 18, 25 25, 32 26", "burn", 3, near)
    art.line("103 24, 103 30, 99 38", "burn", 4, far)
    art.line("96 26, 99 29, 98 33", "burn", 5, far)


def hands(art: Art):
    # Prawa: płomień unosi się nad dłonią
    art.flame("108 108, 103 96, 107 90, 109 96, 113 86, 112 76, 118 82, 120 70, 116 60, 125 68, 128 82, 131 78, 132 90, 137 96, 134 110, 124 120, 113 118", "burn", 2.2, base=2)
    art.flame("114 108, 113 100, 118 94, 119 86, 123 92, 126 88, 129 100, 126 110, 119 113", "burn", 1.7, base=5)
    for tongue in ["113 74 1, 112 68 3, 114 63 1", "122 62 1, 124 57 3, 120 53 1", "134 84 1, 136 79 3, 134 74 1", "107 88 1, 105 84 3, 107 80 1"]:
        art.flame(tongue, "burn", 1.2, tube=True, base=3)
    palm = art.shape("116 116, 124 112, 131 104, 134 110, 134 122, 133 132!, 119 132!, 118 124, 112 119", "skin", puff=7, light=(-0.8, -0.3))
    art.crease("124 114, 126 122, 125 131", -1, palm)
    for finger in ["131 108 7, 132 98 5.5, 129 90 4, 126 86 1.5", "129 108 6, 124 101 4.5, 118 97 3, 115 94 1.2",
                   "126 112 6, 119 107 4.5, 113 105 3, 109 104 1.2", "123 117 6, 116 114 4, 110 113 1.2"]:
        art.tube(finger, "skin", puff=2.6, light=(-0.9, 0.3), bias=0.12)
    cuff = art.shape("117 126!, 126 129, 135 125!, 137 132!, 116 132!", "dark", puff=5)
    art.line("117 126, 126 129, 135 125", "gold", 3, None)
    art.shift(cuff & (art.ys > 130), 1)

    # Lewa: wyciągnięta ku widzowi, otoczona wstęgą ognia
    art.shape("4 112, 10 107, 18 110, 22 118, 21 128, 18 132!, 4 132!, 1 122", "skin", puff=8, light=(0.1, -0.9), bias=0.05)
    art.dots("8 113, 9 113, 10 114, 8 114, 9 114, 10 115, 9 115", "skin", 7)
    for finger in ["7 112 6, 5 104 5, 8 97 3.5, 9 94 1.5", "19 117 5, 22 112 4, 23 106 1.5", "17 124 5, 24 121 4, 27 117 1.5",
                   "16 130 5, 24 129 4, 29 126 1.5"]:
        art.tube(finger, "skin", puff=2.6, light=(0.2, -0.9), bias=0.08)
    for ribbon in ["14 103 1, 24 100 2.5, 33 106 4, 35 117 5, 28 126 4, 18 131 2", "20 98 1, 13 97 2, 6 90 1", "36 118 1, 38 124 2, 36 130 1"]:
        art.flame(ribbon, "burn", 0.8, tube=True, base=4)


def sparks(art: Art):
    art.dots("5 20, 12 34, 34 32, 44 4, 52 7, 105 18, 106 21, 117 8, 112 52, 129 55, 133 33, 118 41, 140 60, 139 112, 104 78, 108 60, 7 47, 27 6, 72 6, 141 22", "burn", 4)
    art.dots("17 42, 18 43, 41 33, 42 34, 105 19, 106 20, 119 40, 128 56, 9 46, 103 77, 71 7", "burn", 6)
    for streak in ["101 40, 103 38", "57 9, 55 7", "136 46, 134 49", "124 24, 126 21"]:
        art.line(streak, "burn", 5)
