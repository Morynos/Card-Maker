"""Popychadło: duch służącego na posyłki; każda z sześciu rąk ma coś do roboty."""

from pixel_art import Art

RAMPS = {
    "wall": "0c0c20 14163a 222650 34386a 4c5288",
    "frame": "1a0e14 3c2228 6a4234 946848 bc9464",
    "ghost": "1c3c64 30649c 5494c4 84c0dc b4e4ec dcf8f4 ffffff",
    "aura": "183060 2c5494 4c88bc",
    "eye": "081428 142c50 2c5c8c",
    "mouth": "0c1838 24406c 4c7c9c",
    "vest": "100c20 282040 443860 685888 9484b0",
    "bow": "30081c 7c1838 c03850 f07c78",
    "silver": "1c2430 44546a 7c90a4 b4c4d0 e4eef4 ffffff",
    "tea": "4c1c30 a84c5c e08c88 ffd0b8 fff8ec",
    "broom": "2c1808 64400e a07830 d8b458 f4e090",
    "feather": "3c1830 843868 cc689c f4a8c4 ffe4ec",
    "paper": "6c5038 bc9868 e8d4a0 fff8dc",
    "ink": "241018 5c2c30",
    "wax": "4c3c38 a49484 dcd4bc fffbe8",
    "flame": "a83c10 f08c20 ffd050 ffffc8",
    "gold": "2c1808 64400e a07018 d8a62c f8d860 fff8c0",
    "sweat": "2c64a8 8cd0f4 f0ffff",
}


def hand(art: Art, x, y, flip=1, bias=0.1):
    """Biała dłoń z czterema zaciśniętymi palcami."""
    art.tube(f"{x} {y} 12, {x + 0.1} {y} 12", "ghost", puff=5, bias=bias)
    for k in range(3):
        art.tube(f"{x - 4 * flip} {y - 4 + k * 4} 4.4, {x + 5 * flip} {y - 4 + k * 4} 4.4", "ghost", puff=2.2, bias=bias + 0.1)


def arm(art: Art, path, bias=0.0):
    return art.tube(path, "ghost", puff=4.5, bias=bias)


def draw(art: Art):
    background(art)
    tail(art)
    back_arms(art)
    head(art)
    vest(art)
    front_arms(art)
    drops(art)


def background(art: Art):
    """Korytarz dla służby: tapeta, portret państwa i kinkiet."""
    art.field(0.2 + art.glow(70, 60, 74, 62) * 0.55, "wall")
    for x in range(4, 144, 16):
        art.line(f"{x} 0, {x} 132", "wall", 1)
        for y in range(8 + (x // 16 % 2) * 9, 132, 18):
            art.dots(f"{x + 8} {y}, {x + 7} {y + 1}, {x + 9} {y + 1}, {x + 8} {y + 2}, {x + 8} {y + 4}", "wall", 3)
    for radius in (50, 40):
        art.shift((art.glow(70, 56, radius, radius * 0.95) > art.dither) & (art.ramp == 0), 1)


def tail(art: Art):
    body = art.shape("42 78!, 36 100, 28 118, 26 134!, 112 134!, 110 118, 104 100, 98 78!", "ghost", puff=17, bias=-0.06)
    for line in ["48 104, 40 120, 42 132", "92 104, 100 120, 96 132", "60 118, 56 132", "80 118, 84 132"]:
        art.crease(line, -1, body)
    art.shift(body & (art.ys > 112) & (art.dither > 0.62), -1)


def back_arms(art: Art):
    """Górna i dolna para zza pleców."""
    # Taca wysoko nad głową
    arm(art, "44 90 9, 22 78 9, 14 58 8, 20 38 8", -0.06)
    art.tube("20 20 5, 20 30 5", "silver", puff=2)
    # Miotełka z piór
    arm(art, "96 90 9, 120 80 9, 130 60 8, 124 42 8", -0.14)
    art.tube("128 50 4, 120 26 4", "broom", puff=2, bias=0.06)
    for path, bias in [("120 26 7, 106 20 9, 100 8 4", 0.0), ("120 26 7, 134 18 9, 140 6 4", -0.06), ("120 27 8, 113 12 10, 108 -2 5", 0.1), ("120 27 8, 126 10 10, 128 -4 5", 0.04), ("120 28 8, 119 10 10, 118 -4 5", 0.16)]:
        plume = art.tube(path, "feather", puff=4, bias=bias)
        art.bands(path, 3, -1, plume, bulge=2)
    art.tube("120 30 8, 120.5 27 8", "gold", puff=3, bias=0.1)
    hand(art, 124, 42, -1)
    # Taca z zastawą
    art.shape("-4 26!, 44 24!, 40 30, 20 33, 0 31", "silver", puff=3, bias=0.12)
    art.line("-2 27, 42 26", "silver", 5)
    pot = art.shape("6 25!, 3 16, 8 9, 17 8, 23 14, 21 25!", "tea", puff=7, bias=0.16)
    art.tube("21 20 4, 27 16 3.4, 29 10 2.6", "tea", puff=2, bias=0.14)
    art.tube("4 12 2.6, -1 14 2.6, 1 21 2.6", "tea", puff=1.6, bias=0.1)
    art.shape("7 10!, 12 6, 18 9!", "tea", puff=3, bias=0.24)
    art.dots("12 5, 13 5, 12 4, 13 4", "gold", 4)
    art.line("5 18, 21 17", "gold", 3, pot)
    art.shape("31 17!, 41 17!, 38 24!, 34 24!", "tea", puff=3, bias=0.2)
    hand(art, 20, 38, 1)


def head(art: Art):
    skull = art.shape("40 56, 41 38, 50 25, 62 19, 76 18, 90 24, 99 37, 101 56, 98 72, 90 84, 78 90, 62 90, 50 84, 43 72", "ghost", puff=18, bias=0.1)
    art.tube("66 22 9, 68 12 7, 76 6 5, 84 9 2", "ghost", puff=4, bias=0.12)
    art.tube("73 21 8, 78 15 6, 86 14 2", "ghost", puff=3, bias=0.02)
    for outline in ["46 42, 56 37, 65 42, 65 60, 56 65, 47 59", "76 42, 86 37, 95 42, 95 59, 86 65, 77 60"]:
        art.shift(art.area(outline) & skull, -1)
    # Wielkie, podkrążone oczy
    for x, look in [(56, 1), (86, -1)]:
        art.tube(f"{x} 48 15, {x} 53 15", "eye", flat=0, outline=None)
        art.tube(f"{x} 50 10, {x} 54 10", "eye", flat=1, outline=None)
        art.tube(f"{x + 1} 53 5, {x + 1.1} 53 5", "ghost", flat=4, outline=None)
        art.dots(f"{x + 1} 53, {x} 53", "ghost", 6)
        art.dots(f"{x - 4} 46, {x - 3} 46, {x - 4} 47", "ghost", 5)
        art.crease(f"{x - 7} 65, {x} 68, {x + 7} 64", -1, skull)
    # Brwi uniesione w przeprosinach
    art.tube("47 36 3.4, 55 31 3.6, 63 29 2.4", "ghost", flat=1, outline=None)
    art.tube("95 36 3.4, 87 31 3.6, 79 29 2.4", "ghost", flat=1, outline=None)
    # Drżący, grzeczny uśmiech
    art.shape("58 72!, 63 74, 68 71, 74 74, 79 71, 85 72!, 81 80, 72 82, 63 80", "mouth", flat=0, outline=None)
    art.line("63 76, 68 74, 74 76, 80 74", "ghost", 5)
    for outline in ["45 68, 52 68, 51 72, 46 72", "91 67, 97 66, 95 71, 91 71"]:
        art.put(art.area(outline) & skull & (art.dither > 0.4), "bow", 3)


def vest(art: Art):
    mask = art.shape("45 92!, 56 90, 71 98!, 87 90, 97 92!, 100 112, 94 122!, 71 118!, 48 122!, 41 112", "vest", puff=8, bias=0.08)
    art.line("71 99, 71 118", "vest", 0, mask)
    for y in (104, 112):
        art.tube(f"66 {y} 3.4, 66.1 {y} 3.4", "gold", puff=2, bias=0.15)
    for outline in ["71 93!, 58 86!, 56 99!", "71 93!, 85 86!, 87 99!"]:
        art.shape(outline, "bow", puff=4, bias=0.06)
    art.tube("71 93 7, 71.1 93 7", "bow", puff=3, bias=0.18)


def front_arms(art: Art):
    """Środkowa para trzyma miotłę i listę, dolna świecę i ścierkę."""
    art.tube("36 134 5, 30 100 5, 27 60 5, 26 52 5", "broom", puff=2.4, bias=0.02)
    arm(art, "47 98 10, 34 108 10, 20 104 9, 28 92 8", 0.06)
    hand(art, 29, 88, 1, 0.14)
    # Lista rzeczy do zrobienia, dłuższa niż powinna
    sheet = art.shape("104 68!, 126 66!, 130 98, 134 124!, 110 128!, 108 98", "paper", flat=2)
    art.shape("102 65!, 128 62!, 128 69!, 103 71!", "paper", puff=3, bias=0.1)
    art.shape("108 124!, 136 121!, 137 128!, 110 131!", "paper", puff=3, bias=0.05)
    for i, y in enumerate(range(76, 121, 7)):
        x = 110 + i * 0.6
        art.line(f"{x + 5} {y}, {x + 16 - i % 3 * 2} {y - 1}", "ink", 1, sheet)
        art.line(f"{x} {y - 1}, {x + 1} {y + 1}", "bow", 2, sheet)
        art.line(f"{x + 1} {y + 1}, {x + 3} {y - 3}", "bow", 2, sheet)
    arm(art, "95 98 10, 106 108 10, 120 106 9, 116 96 8", 0.0)
    hand(art, 116, 91, -1, 0.1)
    # Świecznik
    arm(art, "50 110 9, 50 124 9, 62 128 9", 0.1)
    art.tube("68 108 7, 68 122 7", "wax", puff=3.4, bias=0.1)
    art.flame("64 107!, 63 101, 68 91!, 72 100, 72 107!", "flame", 1.3)
    art.shape("59 121!, 77 121!, 73 128!, 63 128!", "gold", puff=3, bias=0.1)
    hand(art, 68, 129, 1, 0.14)
    # Ścierka
    arm(art, "92 110 9, 96 122 9, 88 130 9", 0.02)
    art.shape("80 122!, 92 119!, 95 134!, 78 136!", "tea", puff=4, bias=0.2)
    hand(art, 88, 127, -1, 0.1)


def drops(art: Art):
    """Krople potu: nawet duch ma dość."""
    for x, y in [(38, 30), (104, 32), (34, 46), (107, 50)]:
        art.shape(f"{x} {y - 4}!, {x + 2.5} {y + 1}, {x} {y + 4}, {x - 2.5} {y + 1}", "sweat", flat=1, outline=0)
        art.dots(f"{x} {y}, {x} {y + 1}", "sweat", 2)
