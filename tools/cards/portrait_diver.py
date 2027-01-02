"""Nurek: ryboludź w mosiężnym hełmie pełnym wody, z harpunem na ramieniu."""

from math import cos, sin, tau

from pixel_art import Art

RAMPS = {
    "sea": "04121c 08222e 0e3642 185058 2a7070 4c9888 80c4a8",
    "kelp": "04140e 0c2c1c 184a2c 2c6c38 4c9444",
    "brass": "1c1008 4c2c10 82501c b47c2c dcac48 f4d880 fffbd0",
    "copper": "1c0c0c 4c2018 823c24 b46038 d89460 f4cca0",
    "verdigris": "1c4c44 388474 70b89c",
    "glass": "08283c 10485c 1c6c7c 389ca0 78d0c4 c8fcec ffffff",
    "fish": "14203c 1e3e62 2c6688 4494a8 70c4bc acecd0 e4ffec",
    "belly": "6c5c4c b4a07c e4d4a4 fff4d0",
    "fin": "3c1024 842c3c cc5448 f4906c ffcc9c",
    "eye": "0c0808 7c4c08 e8a81c fff08c ffffff",
    "mouth": "1c0818 4c1830 8c3848",
    "tooth": "5c6c6c b8c8b8 f0fce8",
    "suit": "1a120c 38281a 5c4630 84684a ac906c d0b894",
    "steel": "0c141c 263844 4c6674 84a0a8 bcd4d4 f4ffff",
    "wood": "1a0e08 46281a 7a4e28 a87840 d0a464",
    "rope": "2a1c0c 6a5028 a08448 ccb070 ecd8a0",
    "bubble": "2c7c84 70c8c0 d0fff0",
}


def draw(art: Art):
    background(art)
    harpoon_back(art)
    body(art)
    helmet(art)
    face(art)
    glass(art)
    hands(art)
    bubbles(art)


def background(art: Art):
    """Dno zatoki: snopy światła, wodorosty i zarys wraku."""
    rays = ((art.xs + art.ys * 0.45) % 34 < 13) * 0.14 * (1 - art.ys / 132)
    art.field(0.62 - art.ys / 210 + rays + (art.noise(6, 5) - 0.5) * 0.14, "sea")
    art.shift(art.area("88 92!, 96 66, 112 54!, 118 20!, 121 20!, 122 52!, 146 48!, 146 100!") & (art.ramp == 0), -1)
    art.shift(art.area("104 30!, 136 28!, 137 30!, 104 32!") & (art.ramp == 0), -1)
    for path in ["6 136 9, 12 112 8, 4 90 7, 11 66 5, 6 48 2", "20 136 8, 15 116 7, 22 98 5, 18 82 2", "138 136 9, 132 114 8, 140 94 6, 134 76 2", "126 136 7, 128 120 6, 122 106 2"]:
        kelp = art.tube(path, "kelp", puff=3.4, bias=-0.04)
        art.bands(path, 5, -1, kelp, bulge=2)
    for x, y, s in [(22, 26, 1), (34, 34, 1), (16, 38, 1)]:
        art.shape(f"{x - 5} {y}, {x} {y - 3}, {x + 5} {y}, {x} {y + 3}", "fish", puff=2, bias=-0.02)
        art.shape(f"{x - 4} {y}!, {x - 9} {y - 3}!, {x - 9} {y + 3}!", "fin", puff=2, bias=-0.05)
        art.dots(f"{x + 2} {y - 1}", "eye", 3)


def harpoon_back(art: Art):
    """Harpun biegnie skosem za ramieniem."""
    art.tube("96 136 6, 112 92 6, 128 44 6", "wood", puff=3, bias=0.04)
    art.tube("127 46 7, 129 40 6", "brass", puff=3, bias=0.1)
    art.tube("129 40 5, 134 24 4, 138 10 3", "steel", puff=2.4, bias=0.1)
    art.shape("141 -2!, 131 14!, 136 14!, 133 26!, 138 25!, 144 15!, 143 8!", "steel", puff=4, bias=0.16)
    art.shape("130 30!, 124 24!, 126 34!, 130 37!", "steel", puff=2, bias=0.05)
    rope = "127 50 4, 138 60 4, 130 74 4, 141 88 4"
    mask = art.tube(rope, "rope", puff=2, bias=0.02)
    art.bands(rope, 4, -1, mask, bulge=0.5)


def body(art: Art):
    suit = art.shape("2 134!, 4 116, 16 104, 36 98, 104 98, 122 104, 134 116, 138 134!", "suit", puff=15, bias=0.06)
    for line in ["24 108, 22 120, 28 132", "114 108, 117 120, 111 132", "12 118, 18 124"]:
        art.crease(line, -1, suit)
    # Płetwy na barkach przebijają skafander
    for outline, ribs in [("20 106!, 6 98, -4 84!, 2 104, -4 112!, 10 118!", ["14 106, 0 90", "12 110, -2 109"]), ("118 106!, 130 100, 138 92!, 136 106, 142 114!, 128 118!", ["124 106, 136 95"])]:
        fin = art.shape(outline, "fin", puff=4, bias=0.02)
        for rib in ribs:
            art.line(rib, "fin", 1, fin)
    # Mosiężny kołnierz na śruby
    collar = art.shape("20 112, 30 98, 50 92, 90 92, 110 98, 120 112, 108 124, 88 130, 52 130, 32 124", "brass", puff=8, bias=-0.02)
    art.crease("28 112, 50 121, 72 123, 92 121, 112 112", -2, collar)
    art.crease("28 113, 50 122, 72 124, 92 122, 112 113", 1, collar)
    for x, y in [(31, 108), (43, 116), (58, 120), (82, 120), (97, 116), (109, 108)]:
        art.tube(f"{x} {y} 6, {x}.1 {y} 6", "copper", puff=3, bias=0.12)
        art.dots(f"{x} {y}, {x - 1} {y}, {x + 1} {y}", "copper", 0)
    for outline in ["24 112, 30 116, 36 122, 30 121", "84 126, 94 124, 92 128, 86 129"]:
        art.put(art.area(outline) & collar & (art.dither > 0.35), "verdigris", 1)


def helmet(art: Art):
    """Kula hełmu; w środku dużego okna widać gospodarza."""
    hose = "104 30 11, 122 34 11, 130 52 11, 124 78 11, 116 98 11"
    mask = art.tube(hose, "copper", puff=5, bias=-0.06)
    art.bands(hose, 5, -2, mask, bulge=1.2)
    shell = art.shape("22 54, 26 34, 38 18, 56 9, 74 8, 92 13, 106 27, 113 44, 113 64, 106 84, 94 97, 74 102, 54 101, 38 94, 27 78", "brass", puff=22, bias=0.03)
    # Zawór na czubku
    art.shape("60 12!, 61 3!, 77 3!, 78 12!", "copper", puff=4, bias=0.05)
    art.shape("56 4!, 82 4!, 81 -2!, 57 -2!", "brass", puff=3, bias=0.12)
    for line in ["40 20, 36 32, 34 42", "98 22, 104 34, 107 44"]:
        art.crease(line, -2, shell)
    # Boczne okienko z kratką
    art.shape("20 44, 27 38, 32 46, 33 62, 28 72, 21 66", "copper", puff=4, bias=0.05)
    art.shape("23 48, 27 45, 29 52, 29 60, 26 65, 23 61", "glass", puff=3, bias=-0.05)
    art.line("26 44, 26 67", "copper", 1)
    art.line("21 55, 31 55", "copper", 1)
    for outline in ["86 14, 98 22, 102 30, 92 24", "40 90, 52 98, 62 100, 48 99", "32 30, 36 26, 36 32, 32 36"]:
        art.put(art.area(outline) & shell & (art.dither > 0.4), "verdigris", 1)
    # Pierścień okna
    art.tube("70 55 78, 70.1 55 78", "copper", puff=5, bias=0.04)
    art.tube("70 55 69, 70.1 55 69", "brass", puff=3, bias=0.1, outline=1)
    art.tube("70 55 64, 70.1 55 64", "glass", flat=1, outline=0)
    for k in range(8):
        a = tau * (k + 0.5) / 8
        x, y = 70 + cos(a) * 37, 55 + sin(a) * 37
        art.tube(f"{x:.1f} {y:.1f} 6, {x + 0.1:.1f} {y:.1f} 6", "brass", puff=3, bias=0.18)
        art.dots(f"{round(x)} {round(y)}", "brass", 0)


def face(art: Art):
    crest = art.shape("56 34!, 58 24!, 65 28, 70 20!, 75 27, 83 23!, 84 34!", "fin", puff=4, bias=0.06)
    for line in ["60 33, 59 26", "70 32, 70 23", "79 33, 82 25"]:
        art.line(line, "fin", 1, crest)
    for outline in ["46 52!, 40 46!, 42 56, 40 66!, 48 64!", "94 52!, 100 46!, 98 56, 100 66!, 92 64!"]:
        art.shape(outline, "fin", puff=3, bias=0.0)
    skin = art.shape("46 52, 49 40, 58 33, 70 31, 82 33, 91 40, 94 52, 93 66, 86 77, 70 82, 54 77, 47 66", "fish", puff=12, bias=0.08)
    art.put(art.area("54 72, 70 75, 86 72, 82 80, 70 83, 58 80") & skin, "belly", 2)
    for x, y in [(66, 38), (73, 37), (69, 42), (62, 43), (77, 42), (50, 66), (90, 66), (53, 70), (87, 70)]:
        art.line(f"{x - 1} {y}, {x} {y + 1}", "fish", 1)
        art.line(f"{x} {y + 1}, {x + 2} {y}", "fish", 1)
    # Wyłupiaste oczy, każde patrzy gdzie indziej
    for x, y, px, py in [(56, 50, 58, 52), (84, 49, 83, 46)]:
        art.tube(f"{x} {y} 17, {x}.1 {y} 17", "fish", puff=6, bias=0.1)
        art.tube(f"{x} {y} 12.5, {x}.1 {y} 12.5", "eye", flat=2, outline=0)
        art.shift((art.ramp == art.names.index("eye")) & (art.ys < y - 2) & (abs(art.xs - x) < 6), 1)
        art.tube(f"{px} {py} 5.4, {px}.1 {py} 5.4", "eye", flat=0, outline=None)
        art.dots(f"{px - 1} {py - 2}, {px - 2} {py - 2}", "eye", 4)
    # Nozdrza, szeroka paszcza, drobne zęby
    art.dots("67 58, 68 59, 73 59, 74 58", "fish", 0)
    art.shape("50 64!, 60 68, 70 69, 80 68, 90 63!, 86 73, 76 77, 63 77, 54 73", "mouth", flat=0, outline=0)
    for i, x in enumerate(range(54, 90, 5)):
        top = 66 + (1 if 58 < x < 82 else 0)
        art.shape(f"{x - 1.5} {top}!, {x + 2} {top}!, {x + 0.3} {top + 5}!", "tooth", flat=2, outline=None)
        if i % 2:
            art.shape(f"{x + 1} {75}!, {x + 4} {75}!, {x + 2.5} {71}!", "tooth", flat=1, outline=None)
    # Wąsy
    for path in ["56 76 2.6, 52 82 2", "84 76 2.6, 88 82 2"]:
        art.tube(path, "fish", puff=1.6)


def glass(art: Art):
    """Woda w hełmie i refleks na szybie."""
    inside = (art.xs - 70) ** 2 + (art.ys - 55) ** 2 < 31 ** 2
    art.put(inside & (art.ramp == art.names.index("glass")) & (art.ys > 66 + (art.xs % 9 < 4)), "glass", 2)
    for line, step in [("44 47, 48 38, 55 31", 6), ("45 50, 50 39, 58 31", 5), ("46 38, 52 32", 5), ("93 72, 97 63", 5), ("90 77, 92 74", 5)]:
        art.line(line, "glass", step)
    for x, y, r in [(92, 36, 4), (88, 31, 3), (50, 72, 3)]:
        art.tube(f"{x} {y} {r}, {x}.1 {y} {r}", "bubble", flat=1, outline=0)


def hands(art: Art):
    """Błoniaste łapy na drzewcu i na pokrętle."""
    x, y = 106, 114
    art.shape(f"{x - 12} {y - 2}, {x - 6} {y - 11}, {x + 7} {y - 10}, {x + 11} {y}, {x + 8} {y + 11}, {x - 8} {y + 11}", "fish", puff=7, bias=0.04)
    for k in range(3):
        art.tube(f"{x + 10} {y - 7 + k * 7} 7, {x} {y - 8 + k * 7} 7, {x - 9} {y - 6 + k * 7} 6", "fish", puff=3.4, bias=0.14)
        art.tube(f"{x - 9} {y - 6 + k * 7} 3, {x - 13} {y - 5 + k * 7} 1.4", "tooth", puff=1.6, bias=0.1)
    art.shape("96 126!, 120 126!, 124 138!, 92 138!", "suit", puff=5, bias=0.12)
    art.line("95 128, 121 128", "brass", 4)
    # Zegar ciśnienia na piersi
    art.tube("66 122 19, 66.1 122 19", "brass", puff=4, bias=0.14)
    art.tube("66 122 13, 66.1 122 13", "tooth", flat=2, outline=0)
    art.line("66 122, 70 118", "fin", 2)
    art.dots("66 117, 61 122, 71 122, 62 118", "suit", 0)


def bubbles(art: Art):
    for x, y, r in [(18, 60, 7), (25, 78, 5), (12, 48, 4), (118, 12, 6), (108, 6, 4), (30, 12, 5), (24, 6, 3), (116, 24, 3), (8, 74, 4)]:
        art.tube(f"{x} {y} {r}, {x}.1 {y} {r}", "bubble", flat=0, outline=None)
        if r > 3:
            art.tube(f"{x} {y} {r - 2}, {x}.1 {y} {r - 2}", "sea", flat=4, outline=None)
        art.dots(f"{x - r // 4} {y - r // 4}", "bubble", 2)
