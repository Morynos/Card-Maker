"""Matka Sukubów: królowa na mrocznym tronie, w złocie i fiolecie. Kompozycja jest symetryczna."""

from pixel_art import Art
from portrait_parts import lock, wing

RAMPS = {
    "night": "0c0a16 151022 221833 34204a 4a2a5e",
    "fire": "2c1244 5a1c6a 98286c d84848 f47c44 ffb860",
    "throne": "0a080e 17141c 262129 3a333a 534a4c 70645e",
    "velvet": "1c0812 360e1e 541628 701e34 8c2c40",
    "rim": "5a1838 a03050 dc5868",
    "skin": "40102c 7a1e46 a83460 cc4c78 e46e90 f698ac ffc4cc",
    "lip": "3a0a20 7c1638 a82c50 dc6c88",
    "hair": "08060a 15101a 261c2a 3c2c3e 5a4456 7c6076",
    "horn": "140a0c 2c181a 4a2c2a 6a463e 8c6656 ac8a72",
    "wing": "1c0814 3e1020 641a2c 8a2834 ac3e3e cc5a48",
    "bone": "0c080c 1e161e 322630 4c3c46",
    "gold": "2a1408 6c4012 a8701e dca238 f8d468 fff4b4",
    "armor": "08060c 18121e 2a2230 40364a 5e5268 82768a",
    "gem": "1c0c3c 4a2490 8450dc c49cff f4e8ff",
    "eye": "10061a 4a1c7c 9a50f0 d4a8ff fffaff",
}

EYE = """
kk...........
.kkkk........
.kkkkkkkk....
..kuvvvvkkk..
..kvwwwwvukk.
...uvwwvvuk..
....uuuuu....
"""

SKULL = """
......hhhhhhhh......
....hhiiiiiiiihh....
...hiijjiiiijjiih...
..hiijjjiiiijjjiih..
..hijjiiiiiiiijjih..
.hiijkkkiiiikkkjiih.
.hijkkkkkjjkkkkkjih.
.hijkkkkiiiikkkkjih.
..hiikkiijjiikkiih..
..hhiiiijkkjiiiihh..
...hhijjikkijjihh...
....hijkijjikjih....
....hikjkjjkjkih....
.....hkhkhhkhkh.....
......h.h..h.h......
"""

INK = {
    "k": ("eye", 0), "u": ("eye", 1), "v": ("eye", 2), "w": ("eye", 4),
}
BONE_INK = {"h": ("throne", 1), "i": ("throne", 3), "j": ("throne", 4), "k": ("throne", 0)}

AXIS = 142  # x' = AXIS - x


def flip(text: str) -> str:
    out = []
    for chunk in text.split(","):
        sharp = "!" if chunk.strip().endswith("!") else ""
        x, *rest = chunk.strip().rstrip("!").split()
        out.append(" ".join([f"{AXIS - float(x):g}", *rest]) + sharp)
    return ", ".join(out)


def both(function, text: str, *args, **options):
    """Ten sam element po obu stronach osi; światło zostaje z lewej."""
    function(text, *args, **options)
    function(flip(text), *args, **options)


def draw(art: Art):
    background(art)
    throne(art)
    for side in (lambda t: t, flip):
        wing(art, side("4 32!, 6 46, 12 62, 22 76, 34 88!, 40 104!, 28 118, 18 119!, 10 122, 0 130!, 0 40!"), [
            side(b) for b in ("42 98 7, 24 95 6, 12 90 6, 6 66 5, 2 34 6", "3 34 4, 0 60 3", "8 88 4, 6 104 3, 2 124 1.5", "14 92 4, 18 106 2.5, 18 120 1")
        ], side("2 34 7, 4 26 6, 10 21 4, 18 19 1"), [side(v) for v in ("14 72, 20 82, 30 88", "10 100, 12 112", "24 98, 26 110", "30 96, 36 106")], bias=0.1)
    hair_back(art)
    body(art)
    face(art)
    hair_front(art)
    horns(art)
    jewels(art)


def background(art: Art):
    art.field(0.15 + art.ys / 260 + (art.noise(9, 8) - 0.5) * 0.3, "night")
    for path in ["6 60, 10 40, 6 26, 14 34, 16 14, 22 30, 24 48, 20 64", "0 132, 0 104, 6 96, 10 108, 16 100, 20 118, 22 132"]:
        both(art.flame, path, "fire", 2.4)
    art.dots("5 8, 12 4, 8 50, 134 42, 128 10, 138 62, 26 6, 118 4, 3 76, 139 84, 133 52, 10 14, 141 8", "fire", 4)


def throne(art: Art):
    # Kolczaste boki oparcia, każdy z purpurową krawędzią światła
    for spike in ["18 20!, 22 0!, 27 16, 34 30!, 30 60, 28 130!, 16 130!, 18 80, 13 56, 17 44!, 9 34!, 19 30", "32 22!, 32 6!, 38 16, 46 20!, 40 30!"]:
        for text in (spike, flip(spike)):
            mask = art.shape(text, "throne", puff=5, bias=-0.05)
            art.strands("20 24, 22 70, 20 130" if text == spike else "122 24, 120 70, 122 130", "28 24, 27 70, 27 130" if text == spike else "114 24, 115 70, 115 130", 3, [-1, 1, -1], mask)
    both(art.line, "18 20, 20 8, 22 1", "rim", 1)
    both(art.line, "9 34, 17 32", "rim", 1)
    arch = art.shape("30 130!, 30 60, 32 34, 44 16, 58 7, 71 4, 84 7, 98 16, 110 34, 112 60, 112 130!", "throne", puff=9, bias=-0.05)
    art.strands("33 120, 34 50, 48 18, 70 7", "39 120, 40 54, 52 24, 70 14", 3, [1, -1], arch)
    art.strands("109 120, 108 50, 94 18, 72 7", "103 120, 102 54, 90 24, 72 14", 3, [1, -1], arch)
    velvet = art.shape("40 130!, 40 60, 44 38, 54 24, 71 18, 88 24, 98 38, 102 60, 102 130!", "velvet", puff=16, bias=-0.12)
    for tuft in ["52 30, 60 40, 71 44, 82 40, 90 30", "42 60, 50 66, 58 62", "84 62, 92 66, 100 60", "44 84, 52 90", "98 84, 90 90"]:
        art.crease(tuft, -1, velvet)
    art.stamp(SKULL, 61, 1, BONE_INK)
    both(art.tube, "60 8 5, 52 6 4, 46 0 2", "throne", puff=2.5, bias=0.1)


def hair_back(art: Art):
    both(art.shape, "71 25!, 56 32, 50 46, 46 64, 42 82, 40 100, 48 110, 62 100, 71 90!", "hair", puff=9, bias=-0.12)
    for path in ["52 58 8, 45 72 8, 38 88 7, 28 100 5, 22 112 4, 26 122 1", "54 66 8, 50 84 8, 44 100 7, 38 116 5, 32 124 1", "48 62 5, 40 72 4, 36 80 2, 38 86 1"]:
        lock(art, path)
        lock(art, flip(path))
    both(art.line, "40 70, 36 77, 36 82", "rim", 1)


def body(art: Art):
    art.shape("64 66!, 64 82, 71 90, 78 82, 78 66!", "skin", puff=5, bias=-0.42)
    # Suknia z czarnego pancerza, zabudowana po szyję
    gown = art.shape("46 96!, 56 90, 64 92, 71 96, 78 92, 86 90, 96 96!, 98 112, 92 132!, 50 132!, 44 112", "armor", puff=13, bias=-0.08)
    both(art.crease, "60 94, 56 110, 60 131", -1, gown)
    panel = art.shape("65 97!, 77 97!, 81 132!, 61 132!", "velvet", puff=6, bias=0.12)
    art.crease("71 104, 71 131", -1, panel)
    both(art.line, "65 97, 63 114, 61 131", "gold", 3, gown | panel)
    both(art.line, "64 97, 62 114, 60 131", "gold", 1, gown)
    for scroll in ["58 100, 53 104, 55 110, 50 114, 52 122", "57 112, 59 118, 55 124", "48 104, 50 108"]:
        both(art.line, scroll, "gold", 2, gown)
    # Wysoki kołnierz
    art.shape("60 78!, 65 82, 71 84, 77 82, 82 78!, 84 90, 78 95, 71 100!, 64 95, 58 90", "armor", puff=5, bias=0.0)
    both(art.line, "60 78, 65 82, 71 84", "gold", 4)
    both(art.line, "58 90, 64 95, 71 100", "gold", 3)
    both(art.line, "62 82, 65 88, 71 90", "gold", 2)
    # Naramienniki z kolcami
    for side in (lambda t: t, flip):
        for plate in ["26 114!, 34 110, 46 106!, 46 118, 36 124, 24 124!", "26 104!, 36 100, 48 98!, 48 110, 38 114, 25 114!", "27 94!, 34 86, 44 82, 52 86!, 52 100, 40 104, 30 102!"]:
            art.shape(side(plate), "armor", puff=6, bias=0.05)
            points = side(plate).split(",")
            art.line(", ".join(p.strip().rstrip("!") for p in points[-3:] + points[:1]), "gold", 3)
        art.line(side("28 103, 40 105, 51 101"), "gold", 1)
        art.shape(side("34 88!, 30 76!, 40 85!, 40 91"), "gold", puff=3, bias=0.1)
        art.shape(side("49 82!, 54 86!, 52 102!, 47 100, 50 92"), "gold", puff=2.5)
        gem(art, *map(float, side("44 94").split()), 3, 5)
        art.shape(side("30 124!, 46 119!, 48 132!, 26 132!"), "skin", puff=7, bias=-0.2)
        art.tube(side("28 125 4, 38 125 4, 48 121 4"), "gold", puff=2, bias=-0.05)


def gem(art: Art, x: float, y: float, w: float, h: float):
    art.shape(f"{x} {y - h}!, {x + w} {y}!, {x} {y + h}!, {x - w} {y}!", "gold", puff=2.5)
    art.shape(f"{x} {y - h + 2}!, {x + w - 1.4} {y}!, {x} {y + h - 2}!, {x - w + 1.4} {y}!", "gem", puff=2, bias=0.05, outline=None)
    art.dots(f"{x - 0.5} {y - 1}", "gem", 4)


def face(art: Art):
    skin = art.shape("71 79, 67 77, 62 70.5, 59 62, 58 50, 61 42, 71 36, 81 42, 84 50, 83 62, 80 70.5, 75 77", "skin", flat=4)
    art.shift(art.area("86 40!, 86 72!, 76 79!, 79 70, 80 58, 80 46") & skin, -1)
    art.shift(art.area("56 38!, 86 38!, 86 46, 71 43, 56 46") & skin, -1)
    art.shift(art.area("56 60!, 61 64, 65 72, 71 79!, 56 76!") & skin, -1)
    art.shift(art.area("63 62, 67 62, 67 67, 63 66") & skin, 1)
    art.shift(art.area("76 62, 79 62, 78 66, 75 66") & skin, 1)
    art.shift(art.area("67 73, 75 73, 73 77, 69 77") & skin, 1)
    # Ciemny cień powiek i świecące oczy
    both(lambda t: art.shift(art.area(t) & skin, -2), "58 54, 62 53, 69 57, 67 61, 60 60")
    art.stamp(EYE, 58, 54, INK)
    art.stamp(EYE, 72, 54, INK, flip=True)
    both(art.line, "58 51, 63 52, 68 55", "hair", 0)
    both(art.line, "59 50, 63 51, 68 54", "hair", 0)
    # Znaki na policzkach
    both(art.line, "61 62, 61 66, 63 69", "skin", 2, skin)
    # Nos
    art.crease("74 58, 73 62, 74 66", -1, skin)
    art.line("71 58, 71 64", "skin", 5)
    art.dots("71 65, 70 65, 71 64", "skin", 6)
    art.line("69 67, 71 68, 73 67", "skin", 1)
    # Usta
    art.shape("66 71!, 69 69.5, 71 70.5, 73 69.5, 77 71!, 71 73", "lip", flat=1, outline=None)
    art.shape("67 72!, 71 73, 76 72!, 73 75, 69 75", "lip", flat=2, outline=None)
    art.line("65 70, 68 71, 71 72, 75 71, 77 70", "lip", 0)
    art.dots("70 74, 71 74", "lip", 3)


def hair_front(art: Art):
    for side in (lambda t: t, flip):
        front = art.shape(side("71 38!, 66 41, 62 46, 59 53, 56 58!, 50 56, 49 48, 53 36, 61 27, 71 24!"), "hair", puff=7, bias=0.0)
        art.strands(side("70 26, 60 32, 53 44, 52 55"), side("71 37, 65 41, 60 47, 57 56"), 5, [1, -1, 0], front)
        art.crease(side("68 31, 61 36, 57 42"), 1, front)
        lock(art, side("56 60 5, 55 72 5.5, 55 84 5, 52 95 4, 48 104 2, 51 108 1"), bias=-0.02)
    art.line("71 24, 71 38", "hair", 0)
    for side in (lambda t: t, flip):
        ear = art.shape(side("43 48!, 50 51, 56 55, 57 62!, 50 58"), "skin", puff=3, bias=0.0)
        art.crease(side("46 50, 51 54, 55 59"), -2, ear)


def horns(art: Art):
    for side in (lambda t: t, flip):
        # Górny odrost, a pod nim główny róg zawinięty w dół i na zewnątrz
        upper = art.tube(side("56 26 9, 56 16 7, 53 9 4, 51 3 1"), "horn", puff=4, bias=-0.05)
        art.bands(side("56 26 9, 56 16 7, 53 9 4, 51 3 1"), 3.2, -1, upper)
        art.tube(side("53 14 3, 56 14 3, 60 14 3"), "gold", puff=1.5, bias=0.1)
        path = side("54 37 12, 49 29 14, 42 26 14, 35 32 12, 34 42 11, 35 51 10, 29 52 7.5, 23 45 4, 17 42 1")
        main = art.tube(path, "horn", puff=6, light=(-0.35, -0.85), bias=-0.05)
        art.bands(path, 3.4, -1, main)
        art.line(side("28 36, 32 26, 40 20, 48 21"), "rim", 2)
        for ring in ["41 19 4, 44 26 4.5, 45 34 4", "25 46 3, 28 49 3.5, 27 54 3"]:
            art.tube(side(ring), "gold", puff=2, bias=0.1)


def jewels(art: Art):
    # Łańcuszki między rogami
    for chain in ["36 57, 42 63, 49 60, 53 52", "47 35, 50 44, 56 47, 60 44"]:
        for text in (chain, flip(chain)):
            mask = art.line_mask(text)
            art.put(mask, "gold", 3)
            art.put(mask & ((art.xs + art.ys) % 3 == 0), "gold", 1)
    for drop in ["35 58, 35 63", "46 34, 46 38"]:
        both(art.line, drop, "gold", 3)
    for x, y in [(35, 66), (107, 66), (57, 68), (85, 68)]:
        gem(art, x, y, 3, 5)
    for x, y in [(46, 41), (96, 41)]:
        art.dots(f"{x} {y}, {x} {y + 1}", "gem", 3)
    # Diadem
    both(art.line, "61 45, 65 46, 68 48, 71 51", "gold", 4)
    both(art.line, "61 46, 65 47, 68 49, 71 52", "gold", 2)
    both(art.line, "64 43, 66 46", "gold", 3)
    gem(art, 71, 48, 3, 5)
    gem(art, 71, 90, 4, 6)
    gem(art, 71, 112, 5, 8)
