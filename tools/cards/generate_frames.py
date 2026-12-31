#!/usr/bin/env python3
"""Rysuje wspólną oprawę kart: tył, przód z okienkiem na portret i nakładkę rzadkości.

Wszystko powstaje na siatce 96×144 i jest powiększane dwa razy do 192×288 (proporcje 2:3).
Gruba ramka i wzór na tyle mają piksel dwa razy większy (siatka 48×72). Położenie okienka,
wstęgi i slotów powtarza src/ui/cards/card_view.gd.

    uv run --with pillow --with numpy tools/cards/generate_frames.py
"""

from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[2] / "assets/cards"
W, H = 96, 144
SCALE = 2
WINDOW = (12, 12, 84, 78)  # okienko na portret: 144×132 px po powiększeniu
BANNER = (10, 77, 86, 93)
SLOTS = [(13, 98), (50, 98), (13, 116), (50, 116)]  # HP, ATK, DEF, MP
SLOT = 15

INK = {
    # granat: od wnęki ramki do rozjaśnionego środka
    "0": "#0b1220", "1": "#101a2d", "2": "#15203a", "3": "#1a2540", "4": "#22304f",
    # złoto
    "a": "#6b440c", "b": "#b27615", "c": "#e4a41f", "d": "#f6cf5e", "e": "#ffe690",
    # pergamin i jego kontur
    "k": "#48202a", "m": "#a86a3a", "n": "#cf9a5a", "o": "#e6bf7c", "p": "#f3d79a", "q": "#fdebbd",
    # ikony
    "r": "#7c1426", "s": "#c92a35", "t": "#ef5148", "u": "#ffb3a0",
    "x": "#1c2f56", "y": "#3a68a8", "z": "#6ea8de", "Z": "#b9defa",
    "S": "#5a6b80", "T": "#9fb2c4", "U": "#e9f3f8", "w": "#6e3a1a",
}

# Narożnik grubej ramki (kratki po 4 px); pozostałe trzy to jego odbicia.
CORNER = """
bcbbbccc
c0.bc000
b0cb.bab
bbbb0b..
bc00ab..
c0bbbc..
c0a...c.
b0b.....
c0a.....
"""

# Na przodzie narożnik jest mniejszy, żeby nie zasłaniał portretu i slotów.
CORNER_SMALL = """
bcbbb
c0.bc
b0cbb
bbbb0
bcb0.
"""

CRESCENT = """
...c..........c...
..c............c..
.ce............ec.
ce..............ec
ce..............ec
ce..............ec
ce..............ec
cee............eec
cce............ecc
bcee..........eecb
.ccee........eecb.
.bcceee....eeeccb.
..bcceeeeeeeeccb..
...bccceeeecccb...
....bbccccccbb....
......bbbbbb......
"""

# Kratka gwiazdy jest dwa razy węższa, bo jej ostrza stoją na osi karty.
CORE = """
.........cc.........
.........cc.........
........eecc........
....cc..eecc..cc....
......cceeccbb......
....cceeeeeecccb....
cceeeeeeeeeeeecccccc
....bbcceeccccbb....
......bbccccbb......
....cc..cccc..cc....
.........cc.........
.........cc.........
"""

SPARK = """
.b.
bcb
.b.
"""

HEART = """
..rr...rr..
.rttr.rssr.
ruuttrtsssr
rutttttsssr
rttttttsssr
.rttttsssr.
..rttsssr..
...rtssr...
....rsr....
.....r.....
"""

SWORD = """
........SSS
.......SUTS
......SUTTS
.....SUTTS.
....SUTTS..
.b.SUTTS...
.cbUTTS....
..cbTS.....
.wbcb......
wmw.cb.....
bw.........
"""

SHIELD = """
....SSS....
SSSSUUTSSSS
SUUZZyyyTTS
STZZzyyyxTS
STZZzyyyxTS
STZzzyyyxTS
STZzzyyxxTS
.STzzyyxTS.
..STzyxTS..
...STxTS...
....SSS....
"""

STAR = """
.....c.....
.c...d...c.
.....d.....
....cec....
...ceeec...
cddeeqeeddc
...ceeec...
....cec....
.....d.....
.c...d...c.
.....c.....
"""

GEM = """
...###...
..#+=-#..
.#+===-#.
#++==---#
.#==---#.
..#=--#..
...###...
"""


def rgba(color: str) -> tuple[int, int, int, int]:
    return (*bytes.fromhex(color[1:]), 255)


def stamp(image: np.ndarray, text: str, x: int, y: int, block: int = 1, flip_x=False, flip_y=False, block_x=0):
    block_x = block_x or block
    rows = text.strip("\n").splitlines()
    width = max(map(len, rows))
    rows = [row.ljust(width, ".") for row in rows]
    if flip_x:
        rows = [row[::-1] for row in rows]
    if flip_y:
        rows = rows[::-1]
    for j, row in enumerate(rows):
        for i, mark in enumerate(row):
            if mark != ".":
                top, left = y + j * block, x + i * block_x
                image[top : top + block, left : left + block_x] = rgba(INK[mark])


def rect(image: np.ndarray, x0: int, y0: int, x1: int, y1: int, ink: str):
    image[y0:y1, x0:x1] = rgba(INK[ink])


def base() -> np.ndarray:
    """Granatowe tło ze ściętymi rogami i gruba złota ramka; wspólne dla obu stron."""
    image = np.zeros((H, W, 4), np.uint8)
    rng = np.random.default_rng(7)
    w, h = W // 2, H // 2
    # Drobny szum odbity w obu osiach, jak na tkaninie.
    noise = rng.random((h // 2, w // 2))
    noise = np.block([[noise, noise[:, ::-1]], [noise[::-1], noise[::-1, ::-1]]])
    for y in range(h):
        for x in range(w):
            if (x in (0, w - 1)) and (y in (0, h - 1)):
                continue
            dx, dy = abs(x - w / 2 + 0.5) / (w / 2), abs(y - h / 2 + 0.5) / (h / 2)
            if x < 4 or y < 4 or x >= w - 4 or y >= h - 4:
                light = 0.95 - 0.8 * min(dx, dy) + (noise[y, x] - 0.5) * 0.5
            else:
                light = 1.75 - 1.35 * (dx**2.4 + dy**2.4) ** 0.7 + (noise[y, x] - 0.5) * 0.4
            image[y * 2 : y * 2 + 2, x * 2 : x * 2 + 2] = rgba(INK["123"[int(np.clip(light * 1.9, 0, 2))]])
    # Zewnętrzna listwa z wnęką po wewnętrznej stronie.
    for x0, y0, x1, y1 in [(4, 4, 92, 6), (4, 138, 92, 140), (4, 4, 6, 140), (90, 4, 92, 140)]:
        rect(image, x0, y0, x1, y1, "c")
    for x0, y0, x1, y1 in [(6, 6, 90, 8), (6, 136, 90, 138), (6, 6, 8, 138), (88, 6, 90, 138)]:
        rect(image, x0, y0, x1, y1, "0")
    # Połysk biegnie po ramce ukośnie, cień leży w przeciwległych rogach.
    rect(image, 26, 4, 46, 6, "d")
    rect(image, 4, 42, 6, 58, "d")
    rect(image, 90, 86, 92, 100, "d")
    for x0, y0, x1, y1 in [(4, 112, 6, 138), (4, 138, 26, 140), (68, 138, 92, 140), (90, 6, 92, 28), (90, 118, 92, 138)]:
        rect(image, x0, y0, x1, y1, "b")
    return image


def corners(image: np.ndarray, pattern: str):
    rows = pattern.strip().splitlines()
    size_x, size_y = len(rows[0]) * 2, len(rows) * 2
    for right in (False, True):
        for bottom in (False, True):
            x = W - 4 - size_x if right else 4
            y = H - 4 - size_y if bottom else 4
            stamp(image, pattern, x, y, 2, right, bottom)


def card_back() -> np.ndarray:
    image = base()
    # Cieńsza, ciemniejsza listwa wewnętrzna.
    for x0, y0, x1, y1 in [(20, 8, 76, 10), (20, 134, 76, 136), (8, 22, 10, 122), (86, 22, 88, 122)]:
        rect(image, x0, y0, x1, y1, "b")
    corners(image, CORNER)
    stamp(image, CRESCENT, 30, 58, 2)
    stamp(image, CORE, 38, 54, 2, block_x=1)
    stamp(image, SPARK, 18, 70, 2)
    stamp(image, SPARK, 72, 70, 2)
    return image


def card_front() -> np.ndarray:
    image = base()
    x0, y0, x1, y1 = WINDOW
    # Dolna połowa: spokojne pole pod statystyki.
    rect(image, 10, 78, 86, 134, "3")
    for y in range(80, 134):
        for x in range(10, 86):
            edge = min(x - 10, 85 - x, 133 - y)
            if edge < 2 or (edge < 6 and (x + y) % 2 == 0 and edge < 4):
                image[y, x] = rgba(INK["2"])
    # Wewnętrzna listwa: jasna krawędź od góry i z lewej, ciemna od środka.
    rect(image, 8, 8, 88, 12, "0")
    for left, right in [(8, 12), (84, 88)]:
        rect(image, left, 8, right, 78, "0")
    rect(image, 8, 8, 88, 9, "d")
    rect(image, 8, 9, 88, 10, "b")
    rect(image, 8, 8, 9, 134, "c")
    rect(image, 9, 9, 10, 134, "b")
    rect(image, 87, 8, 88, 134, "c")
    rect(image, 86, 9, 87, 134, "b")
    rect(image, 8, 134, 88, 135, "c")
    rect(image, 8, 135, 88, 136, "b")
    rect(image, 8, 30, 9, 52, "e")
    rect(image, 87, 30, 88, 46, "e")
    rect(image, 30, 134, 66, 135, "d")
    # Okienko na portret.
    image[y0:y1, x0:x1] = 0
    # Schodkowe zasłony w górnych rogach okienka, żeby ramka wchodziła na obraz.
    for step, depth in enumerate([6, 4, 3, 2, 1, 1]):
        for i in range(depth + 1):
            ink = "0" if i == depth else "b" if i == depth - 1 else "1"
            image[y0 + step, x0 + i] = rgba(INK[ink])
            image[y0 + step, x1 - 1 - i] = rgba(INK[ink])
    corners(image, CORNER_SMALL)
    banner(image)
    stats(image)
    return image


def banner(image: np.ndarray):
    x0, y0, x1, y1 = BANNER
    # Końce wstęgi zawinięte za ramkę, z wcięciem na zewnątrz.
    for side in (0, 1):
        def put(ax, ay, bx, by, ink):
            if side:
                ax, bx = W - bx, W - ax
            rect(image, ax, ay, bx, by, ink)
        put(3, y0 + 3, 14, y1 + 4, "k")
        put(4, y0 + 4, 13, y1 + 3, "o")
        put(4, y0 + 4, 13, y0 + 5, "p")
        put(4, y1 + 1, 13, y1 + 3, "n")
        put(7, y0 + 5, 8, y1 + 1, "n")
        put(3, y0 + 9, 5, y0 + 14, "k")
        put(3, y0 + 10, 4, y0 + 13, "c")
        put(9, y0 + 5, 13, y1, "m")
    rect(image, x0, y0, x1, y1, "k")
    rect(image, x0 + 1, y0 + 1, x1 - 1, y1 - 1, "p")
    rect(image, x0 + 1, y0 + 1, x1 - 1, y0 + 2, "q")
    rect(image, x0 + 1, y1 - 2, x1 - 1, y1 - 1, "n")
    rect(image, x0 + 1, y1 - 3, x1 - 1, y1 - 2, "o")
    for i in range(6):
        for j in range(y0 + 2, y1 - 3):
            if i < 2 or (i + j) % 2 == 0 and i < 5:
                image[j, x0 + 1 + i] = image[j, x1 - 2 - i] = rgba(INK["o"])


def stats(image: np.ndarray):
    # Krzyż oddzielający cztery pola.
    for y in [*range(98, 113), *range(117, 131)]:
        if y not in (99, 129):
            image[y, 47:49] = rgba(INK["a"])
    for x in [*range(31, 45), *range(68, 82)]:
        if x not in (32, 80):
            image[114, x] = rgba(INK["a"])
    for x, y, ink in [(47, 113, "b"), (48, 113, "b"), (46, 114, "b"), (49, 114, "b"), (47, 115, "b"), (48, 115, "b"),
                      (47, 114, "d"), (48, 114, "d")]:
        image[y, x] = rgba(INK[ink])
    for (x, y), icon in zip(SLOTS, [HEART, SWORD, SHIELD, STAR]):
        end = SLOT
        rect(image, x, y, x + end, y + end + 1, "0")  # cień pod slotem
        rect(image, x + 1, y, x + end - 1, y + end, "b")
        rect(image, x, y + 1, x + end, y + end - 1, "b")
        rect(image, x + 1, y, x + end - 1, y + 1, "d")
        rect(image, x, y + 1, x + 1, y + end - 1, "d")
        rect(image, x + 4, y + end - 1, x + end - 4, y + end, "c")
        rect(image, x + 1, y + 1, x + end - 1, y + end - 1, "1")
        rect(image, x + 1, y + 1, x + end - 1, y + 2, "0")
        rows = len(icon.strip("\n").splitlines())
        stamp(image, icon, x + 2, y + 2 + (11 - rows) // 2)


def card_rarity() -> np.ndarray:
    """Białoszara nakładka barwiona kolorem rzadkości: obwódka nazwy i klejnot nad okienkiem."""
    image = np.zeros((H, W, 4), np.uint8)
    x0, y0, x1, y1 = BANNER

    def shade(level: int, alpha: int = 255):
        return (level, level, level, alpha)

    for x in range(x0, x1):
        image[y0, x] = shade(255)
        image[y1 - 1, x] = shade(150)
    for y in range(y0, y1):
        image[y, x0] = shade(225)
        image[y, x1 - 1] = shade(150)
    levels = {"#": 45, "+": 255, "=": 195, "-": 120}
    gem = GEM.strip("\n").splitlines()
    for j, row in enumerate(gem):
        # Lustrzana kopia prawej kolumny daje klejnot parzystej szerokości, równo na środku.
        for i, mark in enumerate(row[:5] + row[4:]):
            if mark != ".":
                image[2 + j, W // 2 - 5 + i] = shade(levels[mark])
    return image


def save(image: np.ndarray, name: str):
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(image).resize((W * SCALE, H * SCALE), Image.Resampling.NEAREST).save(OUT / f"{name}.png")


if __name__ == "__main__":
    save(card_back(), "card_back")
    save(card_front(), "card_front")
    save(card_rarity(), "card_rarity")
