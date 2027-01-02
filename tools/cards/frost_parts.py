"""Elementy wspólne dla portretów Lodowych: bryły lodu, sople, czapy śniegu, sierść i śnieżyca."""

import numpy as np

from pixel_art import Art, curve, parse

LIGHT = np.array([-0.55, -0.83])


def corners(text: str) -> np.ndarray:
    return np.array([point for point, _ in parse(text)])


def path(points) -> str:
    return ", ".join(f"{p[0]:.2f} {p[1]:.2f}!" for p in points)


def gem(art: Art, outline: str, center: str, ramp="ice", bias=0.0, contrast=0.42, edge=0, ridge=1, grain=0.05, clip=None):
    """Bryła z płaskich ścianek zbiegających się w `center`; ton ścianki zależy od jej zwrotu do światła."""
    points, middle = corners(outline), corners(center)[0]
    top = len(art.ramps[art.names.index(ramp)]) - 1
    mask = art.shape(path(points), ramp, flat=1, outline=edge, clip=clip)
    for i, a in enumerate(points):
        b = points[(i + 1) % len(points)]
        side = (a + b) / 2 - middle
        lit = side @ LIGHT / (np.linalg.norm(side) + 1e-6)
        facet = art.area(path([a, b, middle])) & mask
        # W obrębie ścianki ton lekko opada ku dołowi, żeby duże bryły nie były puste.
        drop = (art.ys - middle[1]) / max(np.ptp(points[:, 1]), 1) * 0.16
        value = 0.52 + contrast * lit + bias - drop + (art.dither - 0.5) * grain
        art.put(facet, ramp, 1 + np.clip((value * top).astype(int), 0, top - 1))
    if ridge:
        for a in points:
            inner = a + (middle - a) * 0.08
            art.crease(f"{inner[0]:.2f} {inner[1]:.2f}, {middle[0]:.2f} {middle[1]:.2f}", ridge, mask)
    return mask


def icicle(art: Art, x: float, y: float, length: float, width=3.0, ramp="ice", lean=0.0):
    """Sopel zwisający z (x, y): jasny po lewej, ciemny po prawej."""
    tip = f"{x + lean} {y + length}"
    art.line(f"{x} {y + length * 0.5}, {tip}", ramp, 0)
    mask = art.shape(f"{x - width / 2} {y}!, {x + width / 2} {y}!, {tip}!", ramp, flat=4)
    art.line(f"{x} {y}, {x + lean} {y + length - 1}", ramp, 4)
    art.line(f"{x - width * 0.25} {y}, {x + lean} {y + length * 0.75}", ramp, 6, mask)
    art.shift(art.area(f"{x + width * 0.2} {y}!, {x + width / 2} {y}!, {x + lean + 0.6} {y + length}!") & mask, -1)
    return mask


def icicles(art: Art, text: str, ramp="ice"):
    """Kilka sopli naraz: "x y długość szerokość, ..."."""
    for (x, y, length, width), _ in parse(text):
        icicle(art, x, y, length, width, ramp)


def snow(art: Art, text: str, ramp="snow", bias=0.16, puff=5.0, **options):
    return art.shape(text, ramp, **({"puff": puff, "bias": bias, "light": (-0.3, -0.9), "dither": 0.12} | options))


def tufts(art: Art, line: str, ramp: str, length=7.0, lean=(0.0, 1.0), every=3, width=4.0, bias=0.0, seed=1, outline=0):
    """Rząd kłaków wzdłuż krzywej, każdy trochę inny; `lean` to kierunek włosa.

    Ciemny kontur mają tylko na zewnątrz: między kłakami i na sierści pod nimi jest miękki cień."""
    rng = np.random.default_rng(seed)
    direction = np.array(lean) / np.linalg.norm(lean)
    side = np.array([-direction[1], direction[0]])
    same = art.ramp == art.names.index(ramp)
    union = np.zeros_like(same)
    for x, y in curve(line, steps=8)[::every]:
        root = np.array([x, y])
        size = length * rng.uniform(0.65, 1.25)
        tip = root + direction * size + side * rng.uniform(-0.35, 0.35) * size
        middle = root + direction * size * 0.5 + side * rng.uniform(0, 0.15) * size
        points = [root - side * width / 2 - direction * 2, middle - side * width * 0.42, tip, middle + side * width * 0.42, root + side * width / 2 - direction * 2]
        text = ", ".join(f"{p[0]:.2f} {p[1]:.2f}{'!' if i == 2 else ''}" for i, p in enumerate(points))
        mask = art.shape(text, ramp, puff=2.6, bias=bias + rng.uniform(-0.08, 0.08), outline=None)
        # Cień tylko po jednej stronie kłaka oddziela go od sąsiada.
        away = (art.xs - x) * direction[0] + (art.ys - y) * direction[1] > 1
        art.shift(mask & away & ~np.roll(mask, (-1, -1), (0, 1)), -2)
        union |= mask
    if outline is not None:
        from scipy import ndimage

        art.put(ndimage.binary_dilation(union) & ~union & ~same, ramp, outline)
    return union


def strokes(art: Art, mask, lean, count: int, length=6.0, seed=1, deltas=(-1, 1)):
    """Krótkie pociągnięcia sierści w obrębie maski; `lean` to funkcja (x, y) -> kierunek."""
    rng = np.random.default_rng(seed)
    spots = np.argwhere(mask)
    for i in range(count):
        y, x = spots[rng.integers(len(spots))]
        dx, dy = lean(x, y)
        size = length * rng.uniform(0.6, 1.3) / (np.hypot(dx, dy) + 1e-6)
        bend = rng.uniform(-0.8, 0.8)
        art.crease(f"{x} {y}, {x + dx * size / 2 + bend} {y + dy * size / 2}, {x + dx * size} {y + dy * size}", deltas[i % len(deltas)], mask)


def flakes(art: Art, seed: int, count: int, ramp="snow", streak=(0, 0), avoid=None):
    """Płatki śniegu; `streak` rozciąga je wzdłuż wiatru, `avoid` to maska, której nie zasłaniają."""
    rng = np.random.default_rng(seed)
    top = len(art.ramps[art.names.index(ramp)]) - 1
    for _ in range(count):
        x, y = rng.integers(0, art.w), rng.integers(0, art.h)
        if avoid is not None and avoid[y, x]:
            continue
        art.line(f"{x} {y}, {x + streak[0] * rng.uniform(0.4, 1.4)} {y + streak[1] * rng.uniform(0.4, 1.4)}", ramp, top - rng.integers(0, 2))


def star(art: Art, x: int, y: int, ramp="snow", level=5):
    art.dots(", ".join(f"{x + i} {y + j}" for i, j in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 2), (-2, -2), (2, -2), (-2, 2), (3, 0), (-3, 0), (0, 3), (0, -3)]), ramp, level)


def wisp(art: Art, text: str, delta=1):
    """Smuga mgły albo pary: rozjaśnia tło rastrem, gęściej w środku."""
    from scipy import ndimage

    big = art.reduce(art.tube_mask(text))
    depth = ndimage.distance_transform_edt(big)
    art.shift(big & (depth / (depth.max() + 1e-6) + 0.15 > art.dither), delta)
