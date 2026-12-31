"""Sukub Łowca: bezbronna z pozoru wędrowczyni w kapturze, ze sztyletem ukrytym za plecami."""

from pixel_art import Art
from portrait_parts import horn, lantern, lock, wing

RAMPS = {
    "mist": "0d1620 13212c 1b303d 264450 345a66 48747e 628f96",
    "trunk": "080e14 101a22 182630 23343c 34423f 4c4a3a",
    "far": "14242f 1b303c 25404c",
    "moss": "0e1a14 1c3020 30482a 4a6636 6c8644",
    "light": "7a4a18 bc7c26 e8b44a fbd878 fff2b4 fffce0",
    "metal": "0c0c10 24242a 3e3c40 5e5850 847a68",
    "wood": "120c0a 2a1c16 463024 644632 846044",
    "skin": "40182c 7c3a52 aa5e74 cc8496 e4a6b0 f4c6c8 fee4e0",
    "lip": "6a2238 a84458 cc6474 e89aa0",
    "hair": "08080c 121219 1e1e2a 30303f 4a4a5c 6c6c80",
    "horn": "120a0e 2a1a20 46303a 684c54 8c6e70",
    "wing": "140a14 2a1626 43243a 5c3448 78485a",
    "bone": "100810 24141f 3a2230 543444",
    "hood": "12140c 252a16 3b4222 545a2e 70723c 909050 b0ac6c",
    "cape": "0c1410 182a1e 26402c 385638 507048",
    "patch": "20180e 40321a 625028 846e3a a68e52 c4ae74",
    "linen": "2c221c 6a5846 947f66 baa688 d8c8a8",
    "vest": "14120c 2a2618 423c26 5c5436 7a704a",
    "strap": "180e08 382214 5a3a20 805834",
    "steel": "1a2630 4c6472 8ca6b2 c4d8de f2fcff",
    "eye": "0a080e 3a3c48 6c7684 a4b0ba f4f2f0 d4c8cc ffffff",
}

EYE_FAR = """
k..kkkkkk..
kkkkkkkkkk.
.kkwh#oohk.
.kwwhoohhk.
..kwwhhhw..
...kwwww...
....sssk...
"""

EYE_NEAR = """
...kkkkkkk..k
..kkkkkkkkkkk
.kkwwh#oohkk.
.kwwwhoohhkk.
..wwwwhhhw...
...wwwwwww.k.
....kkkkkk...
"""

INK = {"k": ("eye", 0), "o": ("eye", 1), "h": ("eye", 2), "#": ("eye", 6), "w": ("eye", 4), "s": ("skin", 2)}


def draw(art: Art):
    background(art)
    # Skrzydło wysuwające się spod płaszcza
    wing(art, "14 88!, 6 100, 0 112!, 0 132!, 8 126, 14 131, 22 124, 34 130!, 48 118, 44 104, 28 98", [
        "50 108 5, 36 102 5, 24 96 4, 14 88 5", "14 88 4, 6 98 3, 0 112 2", "15 89 3, 11 106 2.5, 8 126 1", "15 89 3, 22 108 2.5, 22 124 1"],
        "14 88 4, 11 85 3, 7 85 1", ["10 98, 5 114", "18 98, 16 116", "28 104, 30 120"], bias=0.05)
    cloak_back(art)
    dagger(art)
    body(art)
    hood(art)
    face(art)
    hair_front(art)
    cape(art)
    hand(art)
    mist(art)


def background(art: Art):
    light = art.glow(70, 34, 90, 80) * 0.5 + art.glow(120, 64, 24, 24) * 0.25
    art.field(0.12 + light + (art.noise(2, 8) - 0.5) * 0.25, "mist")
    for x, w in [(26, 7), (40, 4), (106, 6), (116, 4), (98, 4), (32, 3), (126, 5)]:
        art.shape(f"{x} 0!, {x + w} 0!, {x + w + 1} 132!, {x - 1} 132!", "far", puff=4, outline=None, bias=-0.1)
    # Bliskie pnie z mchem
    for side in (0, 1):
        def m(text):
            return ", ".join(f"{143 - float(p.split()[0])} {p.split()[1]}" if side else p.strip() for p in text.split(","))
        trunk = art.shape(m("0 0, 14 0, 12 40, 13 80, 18 110, 24 132, 0 132"), "trunk", puff=9, light=(0.6, -0.3), bias=-0.05)
        art.strands(m("2 0, 2 60, 4 131"), m("13 0, 11 60, 20 131"), 4, [-1, 0, 1], trunk)
        for branch in ["12 26 5, 24 18 3, 34 16 2, 44 10 1", "26 17 2, 32 24 1.5, 38 26 1", "12 58 4, 22 52 2, 30 52 1", "13 8 5, 24 4 3, 36 5 1"]:
            text = ", ".join(" ".join([str(143 - float(v[0])) if side else v[0], *v[1:]]) for v in (p.split() for p in branch.split(",")))
            art.tube(text, "trunk", puff=2, bias=0.05)
        moss = art.area(m("9 84, 13 90, 14 106, 20 124, 12 122, 8 102")) & trunk
        art.put(moss & (art.dither > 0.3), "moss", 2)
        art.put(moss & (art.dither > 0.75), "moss", 3)
        for x, y in [(26, 20), (34, 18), (20, 24), (24, 54)]:
            px = 143 - x if side else x
            art.line(f"{px} {y}, {px} {y + 5}", "moss", 2)
    # Gałęzie u góry
    for x, y in [(18, 6), (30, 10), (110, 7), (124, 12), (42, 4), (98, 4)]:
        for i in range(5):
            art.line(f"{x} {y}, {x + (i - 2) * 4} {y + 7}", "trunk", 1)
    # Latarnia na słupie
    art.shape("129 50!, 133 50!, 133 118!, 129 118!", "wood", puff=2.5)
    art.tube("134 54 3, 118 52 2.5", "wood", puff=2)
    art.line("130 64, 126 58, 122 54", "wood", 3)
    lantern(art, 119, 61, 8)


def cloak_back(art: Art):
    cloak = art.shape("50 70, 44 88, 42 110, 40 132!, 140 132!, 128 118, 116 100, 106 80, 90 66", "cape", puff=14, bias=-0.15)
    art.strands("96 80, 108 104, 118 132", "104 80, 124 108, 138 132", 5, [-1, 1, -1], cloak)


def dagger(art: Art):
    """Wystaje spod płaszcza po stronie, której ofiara nie widzi."""
    blade = art.shape("112 112!, 118 104, 126 97, 136 84!, 135 98, 128 108, 118 117!", "steel", puff=4, bias=0.12)
    art.line("115 113, 124 104, 133 92", "steel", 1, blade)
    art.dots("136 82, 136 81, 136 80, 135 83, 137 83, 134 83, 138 83", "steel", 4)
    art.tube("110 107 3, 115 113 3, 121 120 3", "metal", puff=1.5, bias=0.25)
    art.tube("113 116 4, 103 126 4", "strap", puff=2, bias=0.1)
    fist = art.shape("98 120, 104 114, 111 116, 113 122, 108 130, 100 132!, 94 132!", "skin", puff=5, bias=-0.2)
    for finger in ["104 116 4, 110 121 4", "101 120 4, 107 126 4", "98 124 4, 104 130 4"]:
        art.tube(finger, "skin", puff=2.2, bias=-0.12)
    art.crease("96 128, 100 131", -1, fist)


def body(art: Art):
    vest = art.shape("50 92!, 60 90, 74 96, 80 112, 80 132!, 46 132!, 42 116, 43 102", "vest", puff=13, bias=0.0)
    art.crease("60 94, 58 112, 60 131", -1, vest)
    art.crease("61 94, 59 112, 61 131", 1, vest)
    art.crease("72 98, 74 114, 73 131", -1, vest)
    art.shape("47 88!, 58 88!, 54 97, 49 100!", "linen", puff=4)
    for y in (103, 110, 117, 124):
        art.line(f"46 {y}, 52 {y + 5}", "strap", 3, vest)
        art.line(f"52 {y}, 46 {y + 5}", "strap", 2, vest)


def hood(art: Art):
    outer = art.shape(
        "46 12!, 52 7, 64 2, 78 1, 90 6, 98 16, 106 33!, 98 32, 99 42, 104 54, 99 63, 90 70, 74 74, 58 78!, 46 70, 38 62, 40 46, 38 30, 40 20", "hood", puff=16, bias=0.0)
    art.strands("80 4, 92 20, 94 40, 96 60", "70 4, 84 24, 86 46, 82 68", 6, [-1, 0, 1, -1, 0], outer)
    art.crease("98 30, 92 24, 88 14", -1, outer)
    # Rozdarcie i łata
    art.shape("85 19!, 90 23, 91 28, 93 34!, 88 28", "hood", flat=1)
    # Ciemne wnętrze kaptura
    art.shape("46 14!, 54 9, 64 12, 74 20, 80 34, 82 48, 78 62, 66 72, 52 70, 42 60, 42 34", "hair", puff=14, bias=-0.35, outline=None)
    rim = "45 15 3, 55 8 3, 66 12 3, 75 20 3, 80 33 3, 82 48 3, 78 62 3, 68 71 3, 58 77 3"
    art.tube(rim, "hood", puff=1.8, bias=0.22)


def face(art: Art):
    neck = art.shape("62 56!, 63 68, 58 76, 70 74, 74 64, 72 52!", "skin", puff=7, bias=-0.25)
    art.crease("66 62, 65 70", -1, neck)
    skin = art.shape("47 34, 46 42, 48 50, 52 57, 57 62, 61 62, 67 58, 72 51, 74 43, 74 32, 70 24, 60 21, 50 25", "skin", flat=4)
    art.shift(art.area("70 24!, 78 30!, 77 48!, 70 58, 62 64!, 68 53, 71 42") & skin, -1)
    art.shift(art.area("44 24!, 76 20!, 76 33!, 62 29, 46 34!") & skin, -1)
    art.shift(art.area("49 43, 54 43, 54 50, 51 51") & skin, 1)
    art.shift(art.area("62 45, 69 44, 68 51, 63 53") & skin, 1)
    art.shift(art.area("56 57, 61 57, 60 61, 57 61") & skin, 1)
    # Załzawione oczy pod uniesionymi brwiami
    for brow in ["46 33, 49 32, 52 30", "47 32, 50 31, 52 29", "61 30, 65 32, 70 32", "61 29, 65 31, 69 31"]:
        art.line(brow, "hair", 0)
    art.stamp(EYE_FAR, 45, 35, INK)
    art.stamp(EYE_NEAR, 60, 34, INK)
    art.line("62 33, 66 33, 71 34", "skin", 2, skin)
    art.line("48 42, 53 42", "skin", 3, skin)
    art.line("63 41, 69 41", "skin", 2, skin)
    # Nos
    art.line("55 40, 54 44, 53 47", "skin", 3)
    art.line("53 48, 55 49, 58 48", "skin", 1)
    art.line("56 41, 56 45", "skin", 6)
    art.dots("55 46, 56 46", "skin", 6)
    # Rozchylone usta
    art.shape("54 54!, 57 53, 59 53.5, 63 55!, 58 55", "lip", flat=1, outline=None)
    art.shape("55 56!, 58 56, 62 56!, 60 58, 57 58", "lip", flat=2, outline=None)
    art.line("54 55, 58 55, 62 55", "lip", 0)
    art.dots("57 55, 58 55", "eye", 4)
    art.dots("57 57", "lip", 3)
    art.dots("50 44, 50 45, 65 43", "eye", 6)


def hair_front(art: Art):
    fringe = art.shape("50 10!, 62 11, 72 20, 78 34, 76 40!, 71 32, 64 22!, 62 31, 60 41!, 55 34, 52 24!, 48 30, 46 36!, 42 40!, 43 24", "hair", puff=6, bias=0.05)
    art.strands("56 13, 50 20, 46 34", "58 13, 56 26, 59 40", 5, [1, -1, 1], fringe)
    art.strands("62 14, 68 22, 74 36", "66 14, 74 26, 77 36", 3, [1, -1], fringe)
    art.crease("52 17, 57 19, 63 18", 1, fringe)
    for path in ["46 24 6, 42 36 6, 42 50 6, 45 62 5, 44 74 4, 42 82 2, 45 87 1", "44 40 5, 38 48 3, 34 56 2, 36 64 1", "44 20 5, 38 26 3, 32 25 1",
                 "48 56 6, 50 68 5, 46 76 3, 44 80 1", "74 34 6, 76 48 6, 72 60 6, 67 70 5, 65 78 3, 67 84 1", "74 40 3, 73 48 2, 68 51 1"]:
        lock(art, path, bias=0.05)
    horn(art, "46 20 8, 42 17 6, 41 12 3, 42 9 1", every=2.6, bias=0.0)
    horn(art, "72 21 9, 75 16 6.5, 76 11 3, 75 8 1", every=2.6, bias=0.0)


def cape(art: Art):
    under = art.shape("60 78!, 80 76, 100 80, 112 98, 122 132!, 98 132!, 90 116!, 86 112, 72 104!, 64 92", "cape", puff=12, bias=0.05)
    art.strands("78 84, 88 108, 98 130", "98 84, 110 108, 118 130", 6, [-1, 1, 0], under)
    # Rękaw
    sleeve = art.shape("74 106, 84 108, 92 116, 96 126, 94 132!, 66 132!, 68 124, 72 116", "linen", puff=8, bias=-0.02)
    for fold in ["80 110, 78 120, 72 130", "88 114, 86 124, 82 131"]:
        art.crease(fold, -1, sleeve)
    mantle = art.shape(
        "57 80!, 68 73, 82 69, 96 68, 106 74, 112 86, 122 98!, 114 98!, 116 104!, 108 97!, 104 100!, 99 93!, 95 98!, 88 98!, 82 90!, 79 101!, 72 100!, 65 107!, 60 96!, 56 88",
        "patch", puff=12, bias=0.02)
    for fold in ["66 78, 66 92, 65 104", "76 74, 78 86, 78 98", "92 72, 96 82, 98 92", "102 74, 108 84, 114 94", "60 80, 74 76, 90 71"]:
        art.crease(fold, -1, mantle)
    art.crease("84 74, 86 84, 88 96", 1, mantle)
    collar = art.tube("56 78 5, 68 72 6, 84 68 7, 98 64 6", "hood", puff=3, bias=0.0)
    art.crease("62 76, 78 70, 94 66", -1, collar)
    art.shape("50 78!, 56 76!, 52 88, 46 100, 43 104!, 44 90", "cape", puff=4, bias=0.1)
    # Zapinka
    art.shape("55 78, 58 80, 58 84, 55 86, 52 84, 52 80", "strap", puff=3, bias=0.3)
    art.dots("55 81, 54 82, 56 82, 55 83", "patch", 5)


def hand(art: Art):
    """Wyciągnięta w prośbie o pomoc."""
    art.shape("78 126!, 60 125, 44 122, 36 115, 30 112, 24 114, 26 124, 34 130, 40 132!, 78 132!", "skin", puff=6, bias=0.05)
    for finger in ["34 116 5, 26 111 4.5, 18 112 3.5, 12 115 1.5", "30 119 5, 22 116 4, 16 120 3, 13 125 1.5", "30 123 5, 23 121 4, 18 126 3, 17 130 1.5",
                   "33 127 5, 27 126 4, 23 130 3, 23 132 1.5"]:
        art.tube(finger, "skin", puff=2.4, bias=0.05)
    cuff = art.shape("66 122!, 72 126!, 78 120!, 84 124!, 86 132!, 66 132!, 70 128!", "linen", puff=5)
    art.crease("76 124, 77 131", -1, cuff)


def mist(art: Art):
    fog = art.noise(11, 5, (4, 0.6)) + (art.ys - 118) / 40
    art.put((art.ys > 100) & (fog > 0.72 + art.dither * 0.18) & (art.ramp == art.names.index("mist")), "mist", 5)
    art.dots("12 74, 22 69, 23 94, 25 104, 30 107, 107 58, 117 78, 117 82, 124 85, 122 88, 116 100, 143 94, 36 90, 140 68, 104 40", "light", 3)
