"""Mroźny Sukub: lodowe rogi i skrzydła, strój z futrem i wędka nad przeręblem."""

from pixel_art import Art
from portrait_parts import lock, wing

RAMPS = {
    "sky": "1c3158 24406c 2f5280 3f6794 527da6 6b94b6 88acc6",
    "mount": "3c5a7c 587c9e 7a9dba a0bed2 c6dce8 e8f4f8",
    "pine": "142638 1e3a4c 2c5260 44727a a8c8d4 e4f2f6",
    "snow": "5c7ea4 8cacc8 b4cede d6e8f0 f2fafc",
    "water": "15385a 1e4e74 2c6a8e 4289a8 6cb0c4 a4dce2",
    "moon": "8ce0ea c0f4f4 e8fffc",
    "skin": "2c3e74 5672a4 7c9cc6 9cbedc b8d8ec d4ecf6 f2fcff",
    "hair": "4c4e84 7c80b0 a4a8cc c6cae2 e2e6f2 f6fafe ffffff",
    "ice": "1c4a7a 2f76a6 4ea6cc 7cd0e6 b4eef6 ecffff",
    "wing": "24528a 3f7cae 5fa2ca 86c4de b0e2ee d8f8fa",
    "bone": "2a4c80 5c8cba 92bcd8 c4e2f0 ecfaff",
    "leather": "140f12 2a2022 40322f 5a4740 7a6254",
    "strap": "2a180e 5c3a22 8a5c36 b4824e",
    "fur": "7c7488 b0a8b2 d4cccc ece6e0 fcfaf4",
    "eye": "0e1636 1c5c94 38b4dc 84ecf4 e4ffff f4fbff b8cce0",
    "wood": "2a1810 5a361e 8a5a30 b8834a dcb078",
    "lure": "4a1018 a02430 e04848 ff9080",
}

EYE_NEAR = """
kk.............
.kkkkkkkkk.....
..kkkkkkkkkk...
.kkkwoohookkk..
...kwhkhhowwkk.
..kkwhhyhhwwWk.
...kkwyyhwwWk..
.....sssssss...
"""

EYE_FAR = """
......kkkkkk
..kkkkkkkkk.
.kkkoohokkk.
.kwohkhowwk.
.kwhhyhwwkk.
..kwhyhwWk..
....sssss...
"""

INK = {"k": ("eye", 0), "o": ("eye", 1), "h": ("eye", 2), "y": ("eye", 3), "w": ("eye", 5), "W": ("eye", 6), "s": ("skin", 2)}


def draw(art: Art):
    background(art)
    wing(art, "14 62!, 4 68, 0 74!, 0 108!, 6 101, 11 109, 16 113!, 20 107, 30 104!, 38 88!, 26 82, 20 72", [
        "38 88 6, 26 82 5, 19 73 4, 14 62 5", "14 62 4, 6 68 3, 0 76 3", "14 63 3, 6 76 2, 0 92 2", "14 63 3, 12 80 2.5, 13 100 2, 17 114 1"],
        "14 62 4, 16 58 3, 20 56 1", ["5 82, 8 92, 6 100", "18 78, 22 92, 20 104", "24 86, 28 96", "8 80, 2 96"], "wing", "bone", "ice", 0.05)
    wing(art, "102 62!, 112 66, 120 76, 126 87, 130 100!, 124 92, 119 89, 116 106!, 111 99, 108 98, 103 108!, 96 100, 88 92!, 94 80, 99 72", [
        "84 88 6, 94 82 5, 99 74 4, 102 62 5", "102 62 4, 114 68 3, 124 82 2.5, 130 101 1", "103 63 3, 112 80 2.5, 116 107 1", "102 63 3, 105 84 2.5, 103 110 1"],
        "102 62 4, 100 58 3, 97 56 1", ["118 76, 118 88", "108 78, 110 96", "98 86, 100 98", "112 70, 122 88"], "wing", "bone", "ice", 0.05)
    hair_back(art)
    body(art)
    face(art)
    hair_front(art)
    horns(art)
    rod(art)
    snowfall(art)


def background(art: Art):
    halo = art.glow(128, 18, 40, 40)
    art.field(0.1 + art.ys / 150 + halo * 0.4 + (art.noise(4, 9, (3, 0.6)) - 0.5) * 0.25, "sky")
    # Księżyc
    disc = art.area("128 7, 137 11, 140 20, 136 28, 127 31, 119 28, 116 23!, 123 26, 130 24, 134 17, 131 10, 125 7!")
    art.put(disc, "moon", 1)
    art.shift(art.area("131 9, 138 14, 138 22, 134 26, 136 18") & disc, 1)
    art.dots("133 26, 137 17, 131 28", "moon", 0)
    # Góry
    for ridge, bias in [("0 64!, 10 69, 20 66!, 34 78, 50 90!, 0 90!", 0.05), ("84 82!, 96 70!, 104 76, 116 66, 128 58!, 134 63, 144 72!, 144 100!, 84 100!", 0.1)]:
        art.shape(ridge, "mount", puff=8, light=(-0.7, -0.4), bias=bias, outline=None)
    for ridge in ["128 59, 125 68, 129 76, 122 88", "130 62, 134 74, 138 84", "10 69, 8 78", "96 71, 100 80"]:
        art.crease(ridge, -2)
    # Brzeg, jezioro i lód
    art.shape("0 100!, 60 98!, 144 92!, 144 112!, 0 114!", "snow", puff=6, light=(0, -0.8), outline=None, bias=0.1)
    art.field(0.35 + (art.ys - 108) / 60 + (art.noise(6, 3, (5, 0.4)) - 0.5) * 0.5, "water", (art.ys >= 108) & (art.ys < 132))
    art.shape("86 132!, 92 120, 108 116, 126 115, 144 117!, 144 132!", "snow", puff=5, light=(0, -0.8), outline=0, bias=0.12)
    art.shape("0 122!, 12 119, 22 124, 26 132!, 0 132!", "snow", puff=5, light=(0, -0.8), bias=0.1)
    art.shape("112 124, 120 120, 132 120, 140 124, 132 129, 118 129", "water", puff=5, light=(0, 0.8), bias=-0.25)
    art.line("113 123, 120 120, 132 120, 139 123", "ice", 4)
    for crack in ["112 125, 104 128, 98 127", "122 130, 120 131", "139 126, 143 129"]:
        art.line(crack, "snow", 1)
    # Świerki w śniegu
    for x, base, h in [(140, 104, 40), (126, 100, 24), (133, 98, 20), (6, 102, 22), (22, 100, 16)]:
        pine(art, x, base, h)


def pine(art: Art, x: int, base: int, h: int):
    tiers = max(h // 7, 2)
    for i in reversed(range(tiers)):
        top = base - h + i * h / (tiers + 1)
        bottom = top + h / (tiers + 1) * 1.7
        half = 2.5 + (i + 1) * h / tiers / 4.2
        mask = art.shape(f"{x} {top}!, {x + half * 0.5} {(top + bottom) / 2}, {x + half} {bottom}!, {x} {bottom - 1.5}, {x - half} {bottom}!, {x - half * 0.5} {(top + bottom) / 2}",
                         "pine", puff=3, bias=-0.25)
        art.put(art.area(f"{x} {top}!, {x + half * 0.3} {top + 3}, {x - half * 0.7} {bottom - 1.5}!, {x - half * 0.5} {(top + bottom) / 2}") & mask, "pine", 4)
        art.line(f"{x - half * 0.8} {bottom - 2}, {x - half * 0.3} {(top + bottom) / 2}", "pine", 5, mask)


def hair_back(art: Art):
    mass = art.shape("58 17, 46 22, 40 34, 36 50, 30 66, 24 82, 34 88, 52 90, 88 90, 92 70, 94 46, 88 24, 74 15", "hair", puff=12, bias=-0.1)
    art.strands("52 22, 42 44, 34 66, 26 84", "62 20, 52 48, 48 70, 46 90", 7, [-1, 1, 0, -1], mass)
    for path in ["42 60 8, 33 72 8, 26 82 5, 24 88 1", "40 74 8, 28 88 7, 16 102 6, 8 114 5, 8 126 3, 11 132 1", "44 84 7, 32 96 6, 22 110 5, 16 122 3, 18 130 1",
                 "88 60 7, 90 74 6, 88 86 4, 91 92 1"]:
        lock(art, path, bias=0.02)


def body(art: Art):
    neck = art.shape("56 64!, 57 80, 48 86, 36 88, 40 106, 88 106, 94 90, 84 85, 72 82, 70 72!", "skin", puff=14, bias=0.02)
    art.shift(art.area("55 62!, 62 73, 70 77!, 71 84, 62 86, 57 80") & neck, -1)
    art.line("52 92, 60 94, 65 98", "skin", 2, neck)
    art.line("84 91, 76 94, 71 98", "skin", 2, neck)
    # Ramiona oprószone szronem
    left = art.shape("27 98, 32 89, 42 86, 48 94, 48 112, 44 124, 28 124, 25 110", "skin", puff=11, bias=0.08)
    right = art.shape("86 90, 93 89, 98 98, 102 112, 104 126, 92 126, 88 108", "skin", puff=9, bias=-0.02)
    art.dots("32 93, 33 92, 34 93, 33 94, 35 92, 32 96, 36 94, 31 98, 34 96, 93 93, 94 94, 94 96", "skin", 6)
    # Skórzany kaftan, zbyt cienki na ten mróz
    top = art.shape("46 104!, 56 103, 70 104, 86 102!, 93 108, 92 120, 88 132!, 46 132!, 43 118", "leather", puff=13, bias=0.02)
    for seam in ["56 108, 55 120, 58 132", "82 108, 84 120, 81 132"]:
        art.crease(seam, -1, top)
        art.crease(", ".join(f"{float(x) + 1} {y}" for x, y in (p.split() for p in seam.split(","))), 1, top)
    for y in (112, 118, 124):
        art.line(f"65 {y}, 74 {y + 5}", "strap", 3, top)
        art.line(f"74 {y}, 65 {y + 5}", "strap", 2, top)
        art.dots(f"64 {y}, 75 {y}", "fur", 3)
    fur(art, "44 103 7, 56 101 8, 69 103 8, 82 101 8, 92 100 7")
    # Mankiety z futra na ramionach
    art.shape("25 118!, 45 119!, 45 132!, 24 132!", "leather", puff=7)
    fur(art, "24 117 7, 34 118 8, 45 118 7")
    art.shape("33 124!, 36 128!, 33 132!, 30 128!", "ice", puff=2, bias=0.15)
    fur(art, "91 118 6, 98 118 7, 105 117 6")
    # Obroża i naszyjnik z lodu
    collar = art.tube("56 80 5, 62 83 5, 70 81 5", "leather", puff=2.5)
    art.line("58 86, 62 91, 68 93, 74 90, 76 85", "strap", 2)
    for x, y, h in [(67, 82, 7), (68, 93, 9), (61, 91, 5), (75, 90, 5)]:
        w = h * 0.3
        art.shape(f"{x} {y}!, {x + w} {y + h * 0.35}!, {x} {y + h}!, {x - w} {y + h * 0.35}!", "ice", puff=2, bias=0.2)


def fur(art: Art, path: str):
    """Futrzany pas: wałek z wystającymi w obie strony kłakami."""
    from pixel_art import curve

    points = curve(path, steps=8)
    for i in range(0, len(points) - 1, 3):
        x, y, w = points[i]
        lean = 1.6 if i % 2 else -1.2
        art.shape(f"{x - 2.4} {y}!, {x + lean} {y - w * 0.85}!, {x + 2.4} {y}!, {x - lean} {y + w * 0.8}!", "fur", puff=2.5)
    mask = art.tube(path, "fur", puff=3.5, bias=0.12, outline=None)
    for i in range(2, len(points) - 1, 4):
        x, y, w = points[i]
        art.crease(f"{x} {y - w * 0.3}, {x - 1.5} {y + w * 0.35}", -1, mask)


def face(art: Art):
    skin = art.shape("55 48, 54 58, 56 66, 62 72, 69 76, 74 75, 80 69, 84 62, 86 54, 86 44, 80 36, 66 34, 58 40", "skin", flat=4)
    art.shift(art.area("52 44!, 58 48, 57 58, 60 67, 68 76!, 52 74!") & skin, -1)
    art.shift(art.area("54 47!, 62 40, 72 38, 88 42!, 88 32!, 54 32!") & skin, -1)
    art.shift(art.area("72 60, 77 63, 74 70, 69 68") & skin, 1)
    art.shift(art.area("58 58, 65 58, 66 63, 60 63") & skin, 1)
    art.line("85 56, 83 63, 79 69, 74 74", "skin", 5, skin)
    for brow in ["61 44, 66 45, 71 48", "61 45, 66 46, 70 48", "79 49, 83 47, 86 47", "80 49, 83 48"]:
        art.line(brow, "hair", 1)
    art.line("61 46, 66 47, 70 49", "hair", 0)
    art.line("80 50, 84 49", "hair", 0)
    art.stamp(EYE_NEAR, 55, 48, INK)
    art.stamp(EYE_FAR, 76, 51, INK)
    art.dots("60 58, 61 59, 59 59, 60 60", "skin", 6)
    # Nos i uśmiech
    art.line("76 58, 76 61, 75 64", "skin", 2)
    art.line("72 63, 74 64", "skin", 1)
    art.dots("75 61, 75 62", "skin", 6)
    art.shape("68 69.5!, 72 70, 76 69.5!, 74 72, 70 72", "skin", flat=2, outline=None)
    art.line("65 66, 67 68, 71 69, 74 69, 77 67", "skin", 0)
    art.dots("71 71, 72 71", "skin", 5)
    ear = art.shape("33 42!, 40 45, 46 50, 47 56, 45 59!, 39 54", "skin", puff=4, bias=0.05)
    art.crease("36 45, 42 51, 44 57", -2, ear)
    art.crease("38 45, 44 50", 1, ear)
    art.line("45 59, 45 61", "strap", 2)
    art.shape("45 61!, 47.5 65!, 45 71!, 42.5 65!", "ice", puff=2, bias=0.2)


def hair_front(art: Art):
    fringe = art.shape(
        "70 24!, 60 24, 50 34, 42 44!, 50 46, 58 43, 64 38!, 62 45!, 68 40!, 71 49, 70 57!, 75 50, 79 40!, 80 50!, 83 42, 86 48, 90 58, 96 62!, 94 44, 88 28, 80 20, 64 18, 54 24",
        "hair", puff=8, bias=0.05)
    art.strands("64 21, 54 30, 46 43", "70 25, 66 36, 63 43", 5, [-1, 1, 0], fringe)
    art.strands("70 25, 70 40, 70 54", "76 23, 80 36, 80 46", 4, [-1, 1], fringe)
    art.strands("78 23, 86 38, 88 52", "82 22, 92 40, 94 58", 3, [-1, 1], fringe)
    art.line("71 24, 69 30, 68 40", "hair", 1, fringe)
    art.line("71 24, 76 30, 79 40", "hair", 1, fringe)
    shine = art.area("54 32, 62 27, 70 31, 78 28, 88 34, 87 38, 78 33, 70 36, 62 32, 55 36") & fringe
    art.shift(shine, 1)
    for path in ["56 44 7, 53 58 7, 54 74 6, 58 88 5, 56 100 3, 52 105 1", "54 50 4, 57 60 3, 60 65 1", "90 50 7, 86 66 6, 84 80 5, 88 92 3, 86 100 1", "90 44 5, 94 48 2, 98 48 1"]:
        lock(art, path, bias=0.05)


def horns(art: Art):
    """Rogi z brył lodu: płaskie ścianki zamiast obłości."""
    crystal(art, ["60 26!, 52 14!, 46 20!, 48 30!, 55 35!", "51 22!, 40 10!, 38 18!, 40 25!, 50 31!", "42 18!, 31 14!, 30 20!, 40 24!",
                  "33 18!, 24 4!, 25 14!, 31 22!"])
    art.shape("31 20!, 34 21!, 32 29!", "ice", puff=2)
    crystal(art, ["50 36!, 44 33!, 43 38!, 49 43!", "46 34!, 35 30!, 39 38!, 45 39!"])
    crystal(art, ["86 26!, 94 20!, 96 28!, 91 36!, 88 32!", "86 26!, 93 14!, 95 24!, 88 27!", "80 14!, 88 18!, 90 23!, 84 22!", "81 18!, 79 11!, 82 4!, 83 11!, 86 17!"])
    crystal(art, ["91 41!, 92 37!, 97 35!, 95 41!"])


def crystal(art: Art, facets: list[str]):
    for i, facet in enumerate(facets):
        mask = art.shape(facet, "ice", puff=3, light=(-0.5, -0.6), bias=0.05)
        points = [tuple(map(float, p.strip().rstrip("!").split())) for p in facet.split(",")]
        cx, cy = sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points)
        # Krawędzie zbiegają się w środku bryły, a co druga ścianka jest jaśniejsza.
        for j, (x, y) in enumerate(points):
            nx, ny = points[(j + 1) % len(points)]
            if j % 2 == i % 2:
                art.shift(art.area(f"{x} {y}!, {nx} {ny}!, {cx} {cy}!") & mask, 1)
            art.crease(f"{x} {y}, {cx} {cy}", 1, mask)


def rod(art: Art):
    art.tube("101 131 3, 112 92 2.4, 124 54 1.8, 134 34 1.2", "wood", puff=1.5, bias=0.1)
    art.line("134 34, 130 70, 127 124", "snow", 3)
    art.shape("125 122!, 129 122!, 129 126!, 125 126!", "lure", puff=2, bias=0.1)
    art.line("125 124, 128 124", "snow", 4)
    # Dłoń w skórzanej rękawicy
    art.shape("96 124, 100 114, 106 110, 112 113, 113 121, 109 128, 104 132!, 94 132!", "leather", puff=6, bias=0.08)
    for finger in ["103 112 4.5, 109 111 4.5, 112 113 3", "102 116.5 4.5, 109 116 4.5, 113 118 3", "102 121 4.5, 108 121 4.5, 112 123 3"]:
        art.tube(finger, "leather", puff=2.4, bias=0.2)
    fur(art, "91 128 6, 97 130 7, 106 131 6")


def snowfall(art: Art):
    art.dots("8 8, 20 14, 34 5, 60 6, 70 10, 96 8, 108 6, 112 24, 104 36, 16 34, 6 44, 28 40, 22 52, 104 50, 118 46, 138 44, 142 58, 110 54, 128 40, 12 24, 47 8, 98 20", "moon", 2)
    art.dots("26 24, 100 12, 14 50, 120 36, 141 36, 88 8, 3 30, 107 44, 54 11, 136 90, 122 110, 98 106, 6 116", "snow", 3)
    for x, y in [(8, 18), (108, 14), (22, 34)]:
        art.dots(f"{x} {y}, {x - 1} {y}, {x + 1} {y}, {x} {y - 1}, {x} {y + 1}, {x - 2} {y - 2}, {x + 2} {y - 2}, {x - 2} {y + 2}, {x + 2} {y + 2}", "moon", 1)
