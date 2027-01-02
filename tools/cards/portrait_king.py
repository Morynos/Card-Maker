"""Król Lodu: martwy władca w koronie z sopli siedzi na tronie z lodu, wsparty na runicznym mieczu."""

from frost_parts import flakes, gem, icicles, snow, strokes, tufts, wisp
from pixel_art import Art

RAMPS = {
    "sky": "0a1422 101e30 1a2e44 284460 3c6080 5a84a0 84aec2",
    "ruin": "0c1826 16283a 24405a 385a76 547c96",
    "ice": "0c2c48 1a547c 3488ac 62b4cc 98dce6 ccf6f8 ffffff",
    "crown": "0c3060 1c66a8 38a0dc 74d4f4 b4f2fc ffffff",
    "steel": "0a0e16 1c222e 343c4a 545e6c 7c8896 aab6c0 dce6ea",
    "dark": "06080e 10141e 1c222e 2c3442 414b5a",
    "bone": "14181e 3c444c 6c767c 9ca6a8 c8d0cc eef2ea",
    "fur": "1c1e26 42444e 6c6c74 98968f c2beb4 e4e2da ffffff",
    "cape": "0c0a1a 1c1a36 302c56 48427a 645c9c 8a80ba",
    "leather": "120a08 32201a 543628 7a5038 a07450",
    "snow": "3c5c7c 7098b4 a8c8d8 d4e6ee f4fafc ffffff",
    "rune": "0c4870 1c8cc0 50d0f0 b0f4ff",
    "eye": "041428 0c4c9c 1c9cf0 7ce4ff ffffff",
}


def draw(art: Art):
    background(art)
    throne(art)
    cape(art)
    armor(art)
    shoulders(art)
    head(art)
    arms(art)
    sword(art)
    hands(art)
    for text in ["30 120 4, 34 110 5, 31 100 2", "56 126 4, 62 116 4, 58 108 2"]:
        wisp(art, text)
    flakes(art, 41, 46, streak=(4, 2), avoid=art.area("44 20!, 82 20!, 82 66!, 44 66!"))


def background(art: Art):
    art.field(0.2 + art.ys / 260 + art.glow(28, 22, 46, 34) * 0.5 + (art.noise(7, 7, (3, 0.9)) - 0.5) * 0.35, "sky")
    # Ruiny zamku
    for outline in ["8 30!, 12 22!, 16 24!, 19 18!, 22 24!, 22 70!, 8 70!", "3 44!, 6 40!, 13 42!, 14 74!, 3 74!", "-2 58!, 20 56!, 32 62!, 32 96!, -2 96!"]:
        mask = art.shape(outline, "ruin", puff=6, bias=-0.06, outline=None)
        for y in range(28, 96, 5):
            art.line(f"0 {y}, 34 {y}", "ruin", 1, mask & (art.dither > 0.3))
    art.shape("13 28!, 15 26!, 17 28!, 17 34!, 13 34!", "sky", flat=4, outline=1)
    icicles(art, "6 -2 14 3, 2 -2 8 3, 125 -3 15 3, 132 -3 12 4, 138 -3 8 3", "ruin")


def throne(art: Art):
    gem(art, "31 44, 34 30, 42 34, 50 40, 48 62, 32 60", "37 42", bias=-0.04)
    gem(art, "70 30, 80 12, 89 2, 97 14, 94 30, 84 46", "86 16", bias=-0.02)
    gem(art, "89 2, 104 8, 110 20, 104 34, 95 30, 96 14", "100 18", bias=-0.02)
    gem(art, "94 30, 104 20, 118 24, 120 40, 106 54, 92 48", "106 32", bias=-0.02)
    gem(art, "113 30, 124 18, 138 12, 136 28, 128 50, 114 50", "124 29", bias=-0.04)
    gem(art, "138 12, 142 32, 140 58, 128 62, 129 42, 136 28", "135 42", bias=-0.08)
    gem(art, "130 54, 142 58, 146 72, 144 96, 132 90, 126 70", "136 70", bias=-0.02)
    gem(art, "132 92, 146 96, 146 134, 128 134, 126 110", "138 110", bias=-0.1)
    for outline in ["84 7!, 89 2!, 98 5!, 104 9!, 96 10", "112 31!, 124 18!, 138 12!, 136 18, 126 25", "102 20!, 110 20, 118 25!, 112 26, 108 24", "130 54!, 142 58!, 138 62"]:
        snow(art, outline, puff=3)
    icicles(art, "105 24 11 3, 110 25 7 2, 128 25 14 3, 132 21 9 3, 139 30 12 3, 117 30 8 2")
    # Podłokietnik z czaszką
    gem(art, "-4 112, 14 110, 30 114, 30 134, -4 134", "12 124", bias=-0.06)
    icicles(art, "3 114 15 4, 10 114 20 4, 16 114 9 3")
    gem(art, "91 122, 102 116, 120 116, 128 122, 127 134, 92 134", "108 126", bias=-0.12)
    art.shape("96 134!, 96 126, 102 121, 110 121, 115 126, 115 134!", "bone", puff=8, bias=-0.02)
    for x in (100, 109):
        art.tube(f"{x + 1} 131 5.5, {x + 1} 132 5.5", "dark", flat=0, outline=None)
    snow(art, "90 123!, 96 117, 108 114, 122 116, 128 122!, 118 121, 106 120", puff=3)
    icicles(art, "93 121 11 3, 99 120 7 3, 106 119 5 2, 118 120 12 3, 124 121 9 3")


def cape(art: Art):
    right = art.shape("84 72!, 92 56, 108 52, 120 58, 126 76, 134 96, 144 116, 144 134!, 122 134!, 118 112, 106 92, 94 80", "cape", puff=11, bias=0.0)
    for line in ["104 84, 116 104, 122 132", "114 82, 126 104, 130 132", "120 82, 134 108, 138 132", "90 68, 100 60, 112 58", "92 72, 104 66, 116 64"]:
        art.crease(line, -1, right)
        art.crease(", ".join(f"{float(x) + 2} {float(y) - 1}" for x, y in (p.split() for p in line.split(","))), 1, right)
    left = art.shape("18 66!, 28 54, 40 50, 46 60, 42 74!, 30 72", "cape", puff=7, bias=0.02)
    for line in ["40 54, 34 62, 38 72", "34 54, 27 62, 32 70"]:
        art.crease(line, -1, left)
    art.shape("30 98!, 44 98!, 42 120!, 31 118!", "cape", puff=5, bias=-0.15)


def armor(art: Art):
    art.shape("40 62!, 82 62!, 100 80!, 100 116!, 92 134!, 36 134!, 40 100!", "dark", puff=10, bias=-0.12)
    chainmail(art, "84 78!, 98 82!, 112 98!, 104 112!, 90 108!")
    chainmail(art, "46 104!, 92 108!, 92 120!, 46 120!")
    plate = art.shape("44 72!, 50 64!, 59 74!, 72 63!, 83 74!, 84 92!, 74 102!, 58 107!, 46 100!", "steel", puff=10, bias=0.02)
    art.crease("59 74, 58 90, 58 106", 2, plate)
    art.crease("60 74, 59 90, 59 106", -1, plate)
    art.shift(art.area("70 62!, 86 72!, 86 96!, 72 104!") & plate, -1)
    for rune in ["63 76, 67 73, 70 76, 66 80, 63 84", "67 86, 71 80, 75 84, 73 88", "49 98, 52 94, 54 100", "64 100, 67 95, 71 99", "50 76, 53 79, 52 84"]:
        art.line(rune, "rune", 2, plate)
    gorget = art.shape("49 62!, 54 62!, 59 70!, 66 65!, 73 62!, 73 67!, 60 76!, 49 69!", "steel", puff=3, bias=0.14)
    art.shape("54 60!, 68 60!, 66 65!, 60 69!, 56 66!", "dark", flat=0, outline=None)
    # Pas
    art.shape("48 112!, 58 110!, 70 118!, 68 132!, 56 134!, 48 128!", "steel", puff=5, bias=-0.1)
    belt = art.shape("66 120!, 92 115!, 94 123!, 68 129!", "leather", puff=4, bias=0.04)
    art.shape("70 117!, 77 117!, 76 134!, 68 134!", "leather", puff=3, bias=0.12)
    art.dots("82 121, 87 120", "steel", 5)
    return gorget, belt


def chainmail(art: Art, outline: str):
    mask = art.shape(outline, "dark", flat=1)
    art.put(mask & ((art.xs + art.ys) % 2 == 0) & (art.ys % 2 == 0), "steel", 3)
    art.put(mask & ((art.xs + art.ys) % 4 == 1) & (art.ys % 2 == 1), "steel", 2)


def shoulders(art: Art):
    # Futro: dwa wały, jaśniejsze i oszronione na brzegu
    for outline, seed in [("36 74!, 30 62, 34 50, 42 42, 52 42, 54 54, 50 66!", 3), ("70 66!, 78 50, 86 40, 100 40, 112 46, 122 56, 112 58, 98 54, 88 62, 80 76!", 4)]:
        mask = art.shape(outline, "fur", puff=9, bias=-0.02)
        strokes(art, mask, lambda x, y: (x - 60, y - 40), 50, 7, seed)
    tufts(art, "36 46, 30 54, 20 62", "fur", 9, (-1, 0.15), bias=0.14, seed=5, width=5)
    tufts(art, "50 42, 42 43, 34 49", "fur", 8, (-0.5, -1), bias=0.16, seed=6, width=5)
    tufts(art, "34 56, 38 66, 42 72", "fur", 8, (-0.6, 1), bias=-0.05, seed=7, width=5)
    tufts(art, "80 46, 90 39, 102 40, 114 47, 122 56", "fur", 9, (0.7, -0.8), bias=0.14, seed=8, width=5)
    tufts(art, "106 52, 116 58, 124 66", "fur", 11, (1, 0.45), bias=0.06, seed=9, width=5)
    tufts(art, "98 52, 90 60, 82 70", "fur", 9, (0.1, 1), bias=-0.06, seed=10, width=5)
    snow(art, "94 58!, 100 52, 106 54, 112 53, 108 57, 102 59", puff=2, outline=None)
    snow(art, "24 60!, 30 54, 36 52, 32 58, 28 62", puff=2, outline=None)
    # Naramienniki
    for outline, bias in [
        ("102 80!, 114 82!, 126 82!, 124 89!, 108 87!", -0.04), ("84 76!, 96 68!, 110 65!, 120 69!, 126 76!, 129 83!, 114 79!, 104 82!, 92 78!", 0.06),
        ("14 83!, 30 82!, 33 88!, 15 90!", -0.06), ("15 78!, 32 80!, 34 85!, 16 84!", -0.02), ("13 77!, 20 69!, 32 68!, 40 74!, 30 80!", 0.1),
    ]:
        mask = art.shape(outline, "steel", puff=4, bias=bias)
        art.crease(", ".join(p.strip().rstrip("!") for p in outline.split(",")[1:-1]), 1, mask)
    snow(art, "104 74!, 110 71, 118 73!, 112 76", puff=2, outline=None)
    icicles(art, "113 75 6 2, 21 78 6 2, 127 81 6 2")
    for x, y, r in [(43, 70, 11), (79, 71, 13)]:
        art.tube(f"{x} {y} {r}, {x} {y} {r}", "steel", puff=3, bias=0.14)
        art.tube(f"{x} {y} {r - 5}, {x} {y} {r - 5}", "steel", puff=4, bias=0.02, outline=1)
        art.dots(f"{x} {y}, {x} {y - r // 2 + 1}, {x} {y + r // 2 - 1}, {x - r // 2 + 1} {y}, {x + r // 2 - 1} {y}", "steel", 6)
    icicles(art, "76 77 5 2, 79 77 9 3, 82 76 5 2")


def head(art: Art):
    # Hełm za czaszką
    dome = art.shape("49 32!, 54 22, 62 18, 72 20, 78 28, 82 42, 78 54, 72 62!, 60 62!, 50 50!", "steel", puff=10, bias=-0.06)
    art.shift(art.area("70 22!, 84 30!, 84 56!, 70 62!") & dome, -1)
    skull = art.shape("49 38!, 56 33, 66 33, 71 39, 71 47, 68 52, 68 59, 62 62, 57 60, 55 53, 50 48", "bone", puff=8, bias=0.26)
    # Oczodoły, nos i kości policzkowe
    for outline in ["49 41!, 54 41, 58 44, 57 48, 52 48.5, 49 45", "60 44, 64 39, 70 38!, 71.5 43, 68 47, 62 47"]:
        art.shape(outline, "dark", flat=0, outline=None)
    art.flame("50.5 43!, 54 42.5, 57.5 45, 56 47, 52 47", "eye", 0.6, base=1)
    art.flame("61.5 45, 65 41, 69.5 40.5!, 70 43, 67 46, 63 46.5", "eye", 0.6, base=1)
    for line in ["48 39, 53 39, 58 43", "60 43, 64 38, 70 37"]:
        art.line(line, "bone", 1)
    art.shape("59 47!, 61 51!, 59 52!, 58 50!, 56.5 52!", "dark", flat=0, outline=None)
    for line in ["62 48, 66 48, 69 46", "52 48, 55 49"]:
        art.line(line, "bone", 5, skull)
    art.shift(art.area("64 50, 68 49, 67 54, 63 53") & skull, -2)
    # Zęby
    art.put(art.area("56 51!, 67 51!, 66 58!, 58 58!") & skull, "bone", 4)
    art.line("56 54, 61 55, 67 54", "dark", 0)
    for x in (57, 59, 61, 63, 65):
        art.line(f"{x} 52, {x} 57", "bone", 1, skull)
    # Policzki hełmu
    near = art.shape("49 47!, 54 51!, 56 64!, 52 60!, 48 50!", "steel", puff=2, bias=0.16)
    far = art.shape("67 48!, 72 38!, 77 34!, 80 44!, 77 54!, 72 64!, 67 64!", "steel", puff=4, bias=0.0)
    art.crease("67 50, 68 62", 2, far)
    art.shape("78 36!, 83 42!, 80 48!", "steel", puff=2, bias=-0.1)
    icicles(art, "64 60 6 2, 70 62 5 2, 54 62 5 2")
    crown(art)
    return near


def crown(art: Art):
    # Tylne kolce są ciemniejsze
    for outline, center in [("60 24, 62 8, 66 20, 66 26", "63 20"), ("71 24, 73 12, 75 24", "73 20"), ("46 28, 48 15, 51 28", "48 24")]:
        gem(art, outline, center, "crown", bias=-0.3, ridge=0)
    for outline, center, bias in [
        ("42 24, 43 11, 46 22, 50 30, 51 37, 46 34", "46 27", -0.08), ("63 30, 66 12, 70 24, 73 32, 68 36", "68 27", -0.06),
        ("72 30, 76 20, 73 5, 79 16, 79 28, 77 35", "77 23", -0.12), ("49 30, 52 1, 57 18, 62 32, 58 43, 51 37", "54 24", 0.0),
    ]:
        gem(art, outline, center, "crown", bias=bias - 0.14, contrast=0.36, ridge=0)
    band = art.shape("45 30!, 51 31!, 57 35!, 64 29!, 71 29!, 78 26!, 79 33!, 72 33!, 65 35!, 57 41!, 50 37!, 46 36!", "crown", puff=3, bias=0.02)
    gem(art, "55 28, 58 33, 55 38, 52 33", "55 33", "crown", bias=0.25)
    art.dots("55 32, 54 33, 55 33, 56 33, 55 34, 47 33, 69 32, 76 30", "crown", 5)
    icicles(art, "73 33 5 2, 77 33 6 2, 47 36 5 2", "crown")
    for radius in (17, 12):
        halo = (art.glow(55, 16, radius, radius * 1.3) > art.dither * 0.6 + 0.15) & (art.ramp == art.names.index("sky"))
        art.shift(halo, 1)
    return band


def arms(art: Art):
    # Łokcie i kolczuga
    chainmail(art, "6 102!, 24 96!, 34 98!, 24 112!, 8 114!")
    art.shape("1 104!, 8 100!, 12 108!, 22 113!, 8 116!, 1 112!", "steel", puff=4, bias=0.04)
    art.shape("100 99!, 110 97!, 117 104!, 113 114!, 100 117!, 92 113!, 101 108!", "steel", puff=6, bias=0.0)
    art.tube("105 99 4, 105 99 4", "steel", puff=2, bias=0.2)
    art.shape("14 103!, 30 95!, 31 99!, 17 108!", "leather", puff=3, bias=0.06)
    art.shape("78 103!, 90 107!, 88 112!, 76 107!", "leather", puff=3, bias=0.02)
    # Karwasze z runami
    left = art.shape("3 99!, 9 91!, 27 82!, 31 84!, 30 92!, 16 102!, 10 105!", "steel", puff=5, bias=0.1)
    right = art.shape("60 82!, 66 84!, 82 90!, 95 91!, 102 99!, 92 109!, 80 104!, 64 95!", "steel", puff=6, bias=0.06)
    art.line("4 99, 10 92, 27 83", "steel", 6, left)
    art.line("62 84, 82 91, 95 92, 101 99", "steel", 6, right)
    for rune in ["11 95, 14 99, 17 95, 14 93", "18 94, 21 90, 24 92", "22 89, 26 86"]:
        art.line(rune, "rune", 2, left)
    for rune in ["68 88, 73 89, 74 93, 70 92", "77 94, 82 93, 85 96", "86 100, 90 97, 93 101, 88 104"]:
        art.line(rune, "rune", 2, right)
    icicles(art, "22 96 7 2, 70 97 6 2, 80 104 8 3, 83 106 13 4, 87 107 6 2")


def sword(art: Art):
    art.shape("35 124!, 49 124!, 51 136!, 33 136!", "crown", puff=6, bias=0.06)
    art.line("42 124, 42 132", "rune", 2)
    grip = art.shape("39 96!, 46 96!, 46 114!, 39 114!", "leather", puff=3, bias=0.08)
    for y in range(97, 114, 4):
        art.line(f"39 {y}, 45 {y + 3}", "leather", 1, grip)
        art.line(f"45 {y}, 39 {y + 3}", "leather", 4, grip)
    guard = art.shape("21 121!, 25 115!, 29 119!, 38 117!, 42 114!, 47 117!, 56 119!, 60 115!, 64 121!, 61 127!, 54 123!, 47 125!, 42 132!, 37 125!, 30 123!, 24 127!", "steel", puff=4, bias=0.16)
    art.line("25 116, 30 120, 38 118", "steel", 6, guard)
    gem(art, "42 115, 46 120, 42 127, 38 120", "42 120", "crown", bias=0.2)
    art.dots("42 119, 42 120, 41 120, 43 120, 42 121", "crown", 5)
    snow(art, "28 120!, 34 117, 39 118!, 34 121", puff=2, outline=None)
    icicles(art, "32 122 5 2, 52 122 5 2")


def hands(art: Art):
    """Stalowe szpony z płytek: palce obejmują głowicę miecza."""
    art.shape("28 86!, 33 78!, 42 73!, 52 76!, 62 84!, 61 95!, 50 95!, 38 98!, 32 94!", "dark", flat=1)
    art.shape("50 84!, 60 83!, 63 86!, 61 94!, 52 91!", "steel", puff=3, bias=0.04)
    art.shape("29 86!, 34 78!, 42 74!, 46 78!, 36 86!, 30 90!", "steel", puff=4, bias=0.12)
    for finger in [
        "44 75 4, 51 78 4, 55 82 3, 57 86 1", "41 77 4, 48 81 4, 52 86 3, 53 91 1", "38 80 4, 44 85 4, 47 91 3, 48 96 1", "35 84 4, 40 89 4, 43 95 3, 43 100 1",
        "33 89 4, 36 94 3, 38 101 1",
    ]:
        mask = art.tube(finger, "steel", puff=2.2, bias=0.16)
        art.bands(finger, 4.2, -3, mask)
