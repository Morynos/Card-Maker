#!/usr/bin/env python3
"""Generuje podłoże lasu i rozmieszczenie drzew, krzewów i głazów.

Jedno źródło prawdy o mapie: te same krzywe wyznaczają ścieżki na obrazku, granicę chodzenia,
cienie pod drzewami i same drzewa. Wynik to assets/forest/forest_ground.png oraz
data/biomes/forest_layout.tres (ForestLayout). Kolory są wyłącznie z art/specs/palettes/workshop.yaml.

Mapa jest prostokątem ekranu, a nie rombem, więc kamera staje dokładnie na jej brzegu. Odległości
liczymy na podłodze: rzut 2:1 skraca pion o połowę, stąd współrzędne (x, 2y) nazwane tu G.

    uv run --with numpy --with scipy --with pillow --with pyyaml --with contourpy tools/forest/generate_forest.py
"""

from pathlib import Path

import numpy as np
import yaml
from contourpy import contour_generator
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
RAMPS = yaml.safe_load((ROOT / "art/specs/palettes/workshop.yaml").read_text())["ramps"]
NAMES = list(RAMPS)
ID = {name: i for i, name in enumerate(NAMES)}
PALETTE = np.zeros((len(NAMES), 6, 3), np.uint8)
for i, name in enumerate(NAMES):
    for j in range(6):
        c = RAMPS[name][min(j, len(RAMPS[name]) - 1)].lstrip("#")
        PALETTE[i, j] = [int(c[k : k + 2], 16) for k in (0, 2, 4)]

W, H = 1632, 1152  # piksele świata; pokój ma 604x424
TILE = 24 * 2**0.5  # bok kafla w G

# Chata: środek modelu na ekranie; tak samo w scenes/biomes/forest_biome.tscn (Hut).
HUT = np.array([888.0, 336.0])
DOOR = HUT + [-66, 20]  # próg po lewej stronie frontu

# Ścieżki przez punkty kontrolne w pikselach ekranu.
PATHS = [
    [DOOR, (780, 400), (650, 452), (505, 412), (372, 452), (262, 560), (300, 690), (236, 800), (300, 905)],
    [(780, 400), (806, 512), (712, 626), (560, 668), (548, 780), (676, 868), (822, 900), (884, 1010)],
    [(806, 512), (950, 556), (1092, 492), (1236, 520), (1350, 424), (1440, 330)],
    [(1236, 520), (1384, 620), (1392, 760), (1250, 850), (1090, 812), (960, 856), (822, 900)],
    [(300, 690), (420, 742), (548, 780)],
]
# Polany: środek i promienie na ekranie.
GLADES = [((790, 478), (300, 158)), ((262, 632), (150, 84)), ((1420, 372), (130, 86)), ((880, 1000), (170, 62)),
          ((1376, 706), (140, 84)), ((290, 900), (120, 66)), ((620, 726), (120, 56))]
CORRIDOR = 104.0  # pół szerokości przejścia w G
PATH_WIDTH = 25.0  # pół szerokości ubitej ziemi w G

# Rodzaje w kolejności pól `kinds` w ForestLayout: nazwa, promień kolizji w kaflach.
KINDS = [("oak", 0.36), ("birch", 0.26), ("pine", 0.32), ("bush", 0.0), ("fern", 0.0), ("boulder", 0.78), ("stump", 0.5)]
OAK, BIRCH, PINE, BUSH, FERN, BOULDER, STUMP = range(7)
# Korona względem pnia: pół szerokości, dół i góra (piksele).
CROWNS = {OAK: (58, 48, 122), BIRCH: (38, 52, 150), PINE: (38, 14, 165)}

rng = np.random.default_rng(21)


# ---------------------------------------------------------------- szum i krzywe


def noise(x, y, cell, seed):
    """Gładki szum wartości -1..1 o oczku `cell`."""
    lattice = np.random.default_rng(seed).uniform(-1, 1, (64, 64))
    fx, fy = x / cell, y / cell
    ix, iy = np.floor(fx).astype(int), np.floor(fy).astype(int)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    g = lambda a, b: lattice[(iy + b) % 64, (ix + a) % 64]
    return (g(0, 0) * (1 - tx) + g(1, 0) * tx) * (1 - ty) + (g(0, 1) * (1 - tx) + g(1, 1) * tx) * ty


def cells(x, y, seed):
    """Niezależna wartość 0..1 dla każdej całkowitej komórki."""
    lattice = np.random.default_rng(seed).random((256, 256))
    return lattice[np.floor(y).astype(int) % 256, np.floor(x).astype(int) % 256]


def spline(points, step=4.0):
    """Krzywa Catmulla-Roma co ok. `step` pikseli, w G."""
    p = np.array(points, float) * [1, 2]
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        n = max(2, int(np.hypot(*(c - b)) / step))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.vstack(out + [p[-2][None]])


def smooth_min(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


class Field:
    """Pole odległości na siatce co 4 piksele, z zapasem poza mapą."""

    STEP, PAD = 4, 200

    def __init__(self, fn):
        xs = np.arange(-self.PAD, W + self.PAD, self.STEP, float)
        ys = np.arange(-self.PAD, H + self.PAD, self.STEP, float)
        self.xs, self.ys = xs, ys
        self.values = fn(*np.meshgrid(xs, ys))

    def at(self, x, y):
        where = np.stack([(np.asarray(y, float) + self.PAD) / self.STEP, (np.asarray(x, float) + self.PAD) / self.STEP])
        found = map_coordinates(self.values, where.reshape(2, -1), order=1, mode="nearest")
        return found.reshape(where.shape[1:])[()]


path_tree = cKDTree(np.vstack([spline(p) for p in PATHS]))
path_field = Field(lambda x, y: path_tree.query(np.stack([x, 2 * y], -1))[0])


def build_region(x, y):
    """Ujemne tam, gdzie wolno chodzić."""
    d = path_field.values - CORRIDOR
    for (cx, cy), (rx, ry) in GLADES:
        r = np.hypot((x - cx) / rx, (y - cy) / ry)
        d = smooth_min(d, (r - 1) * min(rx, 2 * ry), 90)
    d = d + 22 * noise(x, 2 * y, 170, 1) + 9 * noise(x, 2 * y, 70, 2)
    # Za chatą nie ma przejścia, a mapa kończy się przed brzegiem obrazka.
    back = 172 - np.hypot(x - HUT[0], 2 * (y - HUT[1] + 84))
    d = -smooth_min(-d, -back, 24)
    edge = np.maximum.reduce([104 - x, x - (W - 104), 2 * (176 - y), 2 * (y - (H - 62))])
    d = -smooth_min(-d, -edge, 50)
    return gaussian_filter(d, (3.5, 7.0))


region = Field(build_region)


def find_outlines():
    """Granica chodzenia (pierwsza) i gęstwiny w środku mapy, jako gładkie wielokąty."""
    lines = contour_generator(region.xs, region.ys, region.values).lines(0.0)
    area = lambda p: abs(np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1])) / 2
    outlines = []
    for line in sorted(lines, key=area, reverse=True):
        if area(line) < 2500:  # drobna wysepka: robimy z niej zwykłą trawę
            x, y = np.meshgrid(region.xs, region.ys)
            near = cKDTree(line).query(np.stack([x, y], -1))[0] < 45
            region.values[near] = np.minimum(region.values[near], -30)
            continue
        steps = np.hypot(np.diff(line[:, 0]), 2 * np.diff(line[:, 1]))
        length = np.concatenate([[0], np.cumsum(steps)])
        at = np.linspace(0, length[-1], int(length[-1] / 16), endpoint=False)
        smooth = np.stack([np.interp(at, length, line[:, 0]), np.interp(at, length, line[:, 1])], 1)
        for _ in range(6):  # zaokrągla cyple, na których postać mogłaby się zatrzymać
            smooth = (np.roll(smooth, 1, 0) + 2 * smooth + np.roll(smooth, -1, 0)) / 4
        outlines.append(smooth)
    return outlines


# ---------------------------------------------------------------- rozmieszczenie


class Layout:
    def __init__(self):
        self.items = []  # (x, y, rodzaj, czy ma kolizję)

    def distance(self, x, y, kinds=None):
        best = np.inf
        for ix, iy, kind, _ in self.items:
            if kinds is None or kind in kinds:
                best = min(best, np.hypot(ix - x, 2 * (iy - y)))
        return best

    def add(self, x, y, kind, solid=False):
        self.items.append((float(round(x)), float(round(y)), kind, solid))


def hides_path(x, y, kind):
    """Jaką część ubitej ścieżki i przejścia zasłaniałaby korona (0..1)."""
    half, low, high = CROWNS[kind]
    gx, gy = np.meshgrid(np.linspace(x - half, x + half, 9), np.linspace(y - high, y - low, 9))
    core = np.mean(path_field.at(gx, gy) < PATH_WIDTH + 14)
    walk = np.mean(region.at(gx, gy) < -12)
    return core, walk


def hides_hut(x, y):
    return abs(x - HUT[0]) < 175 and HUT[1] - 30 < y < HUT[1] + 215


def pick_tree(x, y):
    """Drzewo, które nie zasłania drogi, albo None."""
    grove = noise(np.array(x), np.array(2 * y), 330, 9)
    order = [PINE, OAK, BIRCH] if grove > 0.12 else [BIRCH, OAK, PINE] if grove < -0.35 else [OAK, PINE, BIRCH]
    if rng.random() < 0.28:
        order = list(rng.permutation(order))
    for kind in order:
        core, walk = hides_path(x, y, kind)
        if core < 0.05 and walk < 0.3 and not hides_hut(x, y):
            return kind
    return None


def is_near_hut(x, y, margin):
    u = ((x - HUT[0]) / 24 + (y - HUT[1]) / 12) / 2
    v = ((y - HUT[1]) / 12 - (x - HUT[0]) / 24) / 2
    return abs(u) < 2.45 + margin and abs(v) < 1.8 + margin


def place(outlines):
    layout = Layout()
    # 1. Brzeg: szczelny rząd tuż za granicą. Tam, gdzie drzewo zasłoniłoby drogę, rosną krzewy i głazy.
    for line in outlines:
        i = 0
        while i < len(line):
            x, y = line[i]
            gx = region.at(x + 3, y) - region.at(x - 3, y)
            gy = (region.at(x, y + 1.5) - region.at(x, y - 1.5))
            n = np.array([gx, gy]) / (np.hypot(gx, gy) + 1e-9)
            kind = pick_tree(x + n[0] * 16, y + n[1] * 8)
            if kind is None:
                kind = rng.choice([BUSH, BUSH, BUSH, FERN, BOULDER, STUMP], p=[0.26, 0.24, 0.2, 0.1, 0.16, 0.04])
            out = {BOULDER: 30, BUSH: 20, FERN: 16, STUMP: 22}.get(kind, 15)
            x, y = x + n[0] * out, y + n[1] * out / 2
            if not is_near_hut(x, y, 0.35) and layout.distance(x, y) > 27:
                layout.add(x, y, kind)
            i += 3 if kind in (BOULDER, OAK, PINE) else 2
    # 2. Gęstwina za brzegiem; na dole wychodzi poza mapę, żeby korony zakryły jej krawędź.
    for _ in range(26000):
        x, y = rng.uniform(-30, W + 30), rng.uniform(4, H + 118)
        depth = region.at(x, y)
        if depth < 26 or is_near_hut(x, y, 0.3):
            continue
        kind = pick_tree(x, y) if y < H + 40 or depth > 26 else None
        if kind is None:
            if y > H + 20 or layout.distance(x, y) < 42:
                continue
            layout.add(x, y, rng.choice([BUSH, BUSH, FERN, FERN, BOULDER]))
        elif layout.distance(x, y, CROWNS) > 78 and layout.distance(x, y) > 26:
            layout.add(x, y, kind)
    # 3. Pojedyncze drzewa, głazy i pieńki wewnątrz: można je obejść z każdej strony.
    solids = []
    for kinds, count, spacing, clear in (((OAK, BIRCH, PINE), 34, 128, 40), ((BOULDER, STUMP, STUMP), 15, 210, 44)):
        done = 0
        for _ in range(9000):
            if done == count:
                break
            x, y = rng.uniform(110, W - 110), rng.uniform(190, H - 60)
            kind = rng.choice(kinds)
            radius = KINDS[kind][1] * TILE
            if region.at(x, y) > -(radius + 40) or path_field.at(x, y) < PATH_WIDTH + radius + 16:
                continue
            if np.hypot(x - 790, 2 * (y - 470)) < 235 or is_near_hut(x, y, 2.2):
                continue
            if any(np.hypot(x - sx, 2 * (y - sy)) < (spacing if (sk in CROWNS) == (kind in CROWNS) else 80) for sx, sy, sk in solids):
                continue
            if kind in CROWNS and (hides_path(x, y, kind)[0] > 0.24 or hides_hut(x, y)):
                continue
            layout.add(x, y, kind, True)
            solids.append((x, y, kind))
            done += 1
    # 4. Miękkie krzewy i paprocie na trawie, chętnie przy pniach.
    done = 0
    for _ in range(9000):
        if done == 46:
            break
        x, y = rng.uniform(110, W - 110), rng.uniform(190, H - 60)
        if region.at(x, y) > -14 or path_field.at(x, y) < PATH_WIDTH + 22 or is_near_hut(x, y, 1.3):
            continue
        if np.hypot(x - 790, 2 * (y - 470)) < 200 or not 36 < layout.distance(x, y) < 120:
            continue
        layout.add(x, y, rng.choice([FERN, FERN, BUSH]))
        done += 1
    # Przy chacie: krzewy i paprocie u podmurówki.
    for dx, dy, kind in ((-124, 4, BUSH), (124, 22, BUSH), (96, 44, FERN), (142, 4, FERN), (-140, -10, FERN)):
        layout.add(HUT[0] + dx, HUT[1] + dy, kind)
    return layout


def find_sun_spots():
    """Miejsca, w których słońce przebija się przez korony."""
    spots = []
    for _ in range(4000):
        x, y = rng.uniform(120, W - 120), rng.uniform(210, H - 70)
        if region.at(x, y) < -30 and all(np.hypot(x - a, 2 * (y - b)) > 270 for a, b in spots) and not is_near_hut(x, y, 1.5):
            spots.append((round(x), round(y)))
    return spots


# ---------------------------------------------------------------- podłoże

# Drobne rysunki na trawie: litera to przesunięcie tonu albo kolor z `colors`.
TUFTS = [["a.a..", ".ab.a", ".bab.", "..b.."], [".a.", "a.b", "bab", ".b."], ["a...a.", ".a.b..", ".bab.b", "..bb.."], ["a.a", ".b."]]
CLOVER = [".a.a.", "aba.a", ".b.a.", "a.b.."]
FLOWERS = [[".p.", "pcp", ".p.", ".s."], ["p.", "s."], [".p.p", "pcps", ".s.."], [".p", "ps", "s."]]
LEAVES = [["ab"], ["a.", "ba"], [".a", "ab"], ["ab", "b."]]
PEBBLES = [["ll", "dd"], [".ll.", "lmmd", ".dd."], ["lm", "md"], [".lll.", "lmmmd", "lmmdd", ".ddd."]]
MOSS = [["..aaa..", ".aabaa.", "aabaabb", ".bbabb.", "..bbb.."], [".aa..", "aabaa", ".bbb."]]
MUSHROOM = [[".cc.", "cwcc", ".ss."], [".c.", "cwc", ".s."]]
TWIG = [["a......", ".aa..a.", "...aaa.", ".....ba"], ["....a", "..aa.", "ab..."]]


class Ground:
    def __init__(self, layout):
        self.y, self.x = np.mgrid[0:H, 0:W].astype(float)
        self.ramp = np.full((H, W), ID["grass"])
        self.layout = layout
        self.depth = region.at(self.x, self.y)
        self.trail = path_field.at(self.x, self.y)
        self.tone = np.zeros((H, W))

    def paint(self):
        x, y = self.x, self.y
        gy = 2 * y
        # Trawa: wielkie plamy, mniejsze kępy i źdźbła 2x4 piksele.
        blades = cells(x / 2 + np.floor(y / 4) * 0.5, y / 4, 11)
        tone = 2.55 + 0.55 * noise(x, gy, 230, 12) + 0.42 * noise(x, gy, 58, 13) + 0.62 * (blades - 0.5)
        ragged = 5 * noise(x, gy, 9, 14) + 9 * noise(x, gy, 34, 15)
        clearing = np.hypot((x - 790) / 290, (y - 470) / 150)
        tone += 0.4 * np.clip(1.1 - clearing, 0, 0.6) / 0.6
        # Mech i suchsza trawa: inna rampa, ta sama jasność.
        mossy = noise(x, gy, 120, 16) + 0.35 * noise(x, gy, 26, 17) + 0.25 * (blades - 0.5)
        self.ramp[mossy > 0.52] = ID["moss"]
        self.ramp[mossy < -0.62] = ID["leaf"]
        tone = tone - 0.35 * (mossy > 0.52)
        # Pod gęstwiną ziemia ciemnieje.
        shade = np.clip((self.depth + ragged + 8) / 62, 0, 1)
        self.ramp[(self.depth + ragged > 30)] = ID["pine"]
        tone = tone * (1 - shade) + (1.15 + 0.7 * (blades - 0.5) + 0.35 * noise(x, gy, 40, 18)) * shade
        self.tone = tone
        self._shadows(ragged)
        self._trail(ragged, blades)
        self._details()

    def _shadows(self, ragged):
        """Cienie koron i ciemna obwódka przy podstawie; światło pada z lewej góry."""
        light = np.zeros((H, W))
        for ix, iy, kind, _ in self.layout.items:
            crown = {OAK: (62, 27), BIRCH: (40, 18), PINE: (42, 20), BUSH: (25, 10), FERN: (20, 8), BOULDER: (33, 14), STUMP: (24, 10)}[kind]
            shift = 14 if kind in CROWNS else 5
            x0, x1 = int(max(0, ix - 90)), int(min(W, ix + 110))
            y0, y1 = int(max(0, iy - 50)), int(min(H, iy + 60))
            if x0 >= x1 or y0 >= y1:
                continue
            sx, sy = self.x[y0:y1, x0:x1], self.y[y0:y1, x0:x1]
            r = np.hypot((sx - ix - shift) / crown[0], (sy - iy - shift * 0.3) / crown[1]) + ragged[y0:y1, x0:x1] / 60
            base = np.hypot((sx - ix - 3) / 15, (sy - iy - 1) / 7)
            deep = 0.85 * (r < 1) + 0.5 * (base < 1)
            light[y0:y1, x0:x1] = np.maximum(light[y0:y1, x0:x1], deep)
        # Cień chaty kładzie się w prawo-dół.
        u = ((self.x - HUT[0]) / 24 + (self.y - HUT[1]) / 12) / 2
        v = ((self.y - HUT[1]) / 12 - (self.x - HUT[0]) / 24) / 2
        hut = (u > -2.5) & (u < 3.5) & (v > -1.8) & (v < 1.95)
        self.shadow = np.maximum(light, 1.05 * hut)
        self.tone -= self.shadow

    def _trail(self, ragged, blades):
        x, y = self.x, self.y
        width = PATH_WIDTH + 7 * noise(x, 2 * y, 110, 20)
        # Przed progiem ziemia jest wydeptana szerzej.
        porch = np.hypot(x - DOOR[0] + 10, 2 * (y - DOOR[1] - 12)) - 62
        d = np.minimum(self.trail - width, porch) + 0.8 * ragged
        soil = d < 0
        grain = cells(x / 3 + np.floor(y / 2) * 0.37, y / 2, 21)
        tone = 2.6 + 0.5 * noise(x, 2 * y, 46, 22) + 0.7 * (grain - 0.5) + 0.55 * np.clip(-d / 22, 0, 1)
        # Ścieżka jest lekko wgłębiona: górny brzeg rzuca cień, dolny łapie światło.
        above = np.roll(d, 3, axis=0)
        below = np.roll(d, -2, axis=0)
        tone = np.where(above >= 0, tone - 1.15, np.where(below >= 0, tone + 0.55, tone))
        self.ramp = np.where(soil, ID["soil"], self.ramp)
        self.tone = np.where(soil, tone - 0.8 * self.shadow, self.tone)
        # Przejście: przetarta trawa przy ścieżce i kępki, które na nią zachodzą.
        fringe = (d >= 0) & (d < 17)
        worn = fringe & (cells(x / 3, y / 2, 23) > 0.5 + d / 34)
        self.ramp = np.where(worn, ID["soil"], self.ramp)
        self.tone = np.where(worn, 2.1 - 0.6 * self.shadow, self.tone)
        rim = fringe & ~worn & (d < 7)
        self.tone = np.where(rim, self.tone - 0.55 + 0.9 * (blades > 0.62), self.tone)
        self.soil = d

    def stamp(self, x, y, rows, colors, shaded=True):
        """Mały rysunek; `colors` daje (rampa, ton), a rampa None zmienia tylko ton tła."""
        x0, y0 = int(x - len(rows[0]) / 2), int(y - len(rows))
        if not (0 <= x0 and 0 <= y0 and x0 + len(rows[0]) <= W and y0 + len(rows) <= H):
            return
        dark = 0.8 * self.shadow[y0, x0] if shaded else 0
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in colors:
                    ramp, tone = colors[ch]
                    if ramp is None:
                        self.tone[y0 + j, x0 + i] = np.round(self.tone[y0 + j, x0 + i]) + tone
                    else:
                        self.ramp[y0 + j, x0 + i] = ID[ramp]
                        self.tone[y0 + j, x0 + i] = max(tone - dark, 0)

    def _scatter(self, count, test):
        """Losuje punkty, dla których `test(głębokość lasu, odległość od brzegu ścieżki, x, y)`."""
        xs, ys = rng.integers(6, W - 6, count), rng.integers(8, H - 4, count)
        for x, y in zip(xs, ys):
            if test(self.depth[y, x], self.soil[y, x], x, y) and not is_near_hut(x, y, 0.1):
                yield x, y

    def _details(self):
        pick = lambda options: options[rng.integers(len(options))]
        for x, y in self._scatter(5200, lambda depth, soil, x, y: soil > 5 and depth < 40):
            self.stamp(x, y, pick(TUFTS), {"a": (None, 1.0), "b": (None, -0.9)})
        for x, y in self._scatter(1300, lambda depth, soil, x, y: -2 < soil < 12):  # kępki na brzegu ścieżki
            self.stamp(x, y, pick(TUFTS), {"a": ("grass", 3.3), "b": ("grass", 1.8)})
        for x, y in self._scatter(900, lambda depth, soil, x, y: soil > 8 and depth < 20):
            self.stamp(x, y, CLOVER, {"a": ("leaf", 3), "b": ("leaf", 2)})
        for x, y in self._scatter(520, lambda depth, soil, x, y: soil > 10):
            self.stamp(x, y, pick(MOSS), {"a": ("moss", 2.8), "b": ("moss", 1.9)})
        for x, y in self._scatter(620, lambda depth, soil, x, y: soil < -3):
            self.stamp(x, y, pick(PEBBLES[:3]), {"l": ("stone", 4), "m": ("stone", 3), "d": ("stone", 1.6)})
        for x, y in self._scatter(420, lambda depth, soil, x, y: soil > 2 and depth < 60):
            self.stamp(x, y, pick(PEBBLES), {"l": ("stone", 4), "m": ("stone", 3), "d": ("stone", 1.4)})
        autumn = [("amber", 2), ("amber", 1.6), ("roof", 3), ("roof", 4), ("sprout", 3), ("cloth_red", 2.4)]
        for x, y in self._scatter(5200, lambda depth, soil, x, y: self.shadow[y, x] > 0.5 or rng.random() < 0.16):
            ramp, tone = pick(autumn)
            self.stamp(x, y, pick(LEAVES), {"a": (ramp, tone), "b": (ramp, tone - 0.9)})
        for x, y in self._scatter(420, lambda depth, soil, x, y: depth < 50):
            self.stamp(x, y, pick(TWIG), {"a": ("bark", 3), "b": ("bark", 4)})
        for x, y in self._scatter(420, lambda depth, soil, x, y: soil > 8 and self.shadow[y, x] > 0.5 and depth < 40):
            self.stamp(x, y, pick(MUSHROOM), {"c": pick([("cloth_red", 3), ("roof", 4)]), "w": ("paper", 4), "s": ("paper", 3)})
        # Kwiatki rosną kępami jednego koloru.
        kinds = [("paper", 4.6, "amber", 3), ("amber", 3.4, "amber", 2), ("violet", 3.4, "amber", 4), ("cloth_blue", 4, "paper", 4)]
        for x, y in self._scatter(430, lambda depth, soil, x, y: soil > 14 and depth < -16 and self.shadow[y, x] < 0.5):
            petal, tone, core, core_tone = pick(kinds)
            for _ in range(rng.integers(3, 9)):
                fx, fy = int(x + rng.normal(0, 13)), int(y + rng.normal(0, 7))
                if 6 < fx < W - 6 and 8 < fy < H - 4 and self.soil[fy, fx] > 5 and not is_near_hut(fx, fy, 0.15):
                    self.stamp(fx, fy, pick(FLOWERS), {"p": (petal, tone), "c": (core, core_tone), "s": ("leaf", 2)})

    def image(self):
        tone = np.clip(np.floor(self.tone + 0.5), 0, 5).astype(int)
        colors, index = np.unique(self.ramp * 6 + tone, return_inverse=True)
        img = Image.fromarray(index.reshape(H, W).astype(np.uint8), "P")
        img.putpalette(PALETTE[colors // 6, colors % 6].tobytes())
        return img


# ---------------------------------------------------------------- zapis


def write_layout(layout, outlines, spots):
    items = sorted(layout.items, key=lambda item: item[1])
    vec = lambda points: "PackedVector2Array(%s)" % ", ".join(f"{x:.6g}, {y:.6g}" for x, y in points)
    # Im głębiej w lesie, tym ciemniej.
    shades = [np.clip(1.02 - max(region.at(x, y) - 20, 0) / 420, 0.62, 1) * rng.uniform(0.94, 1.04) for x, y, _, _ in items]
    lines = ['[gd_resource type="Resource" script_class="ForestLayout" format=3]', "",
             '[ext_resource type="Script" path="res://src/world/forest_layout.gd" id="layout"]',
             '[ext_resource type="Script" path="res://src/world/forest_kind.gd" id="kind"]']
    for name, _ in KINDS:
        lines.append(f'[ext_resource type="Resource" path="res://data/biomes/forest_kinds/{name}.tres" id="{name}"]')
    lines += ["", "[resource]", 'script = ExtResource("layout")', f"size = Vector2({W}, {H})",
              "kinds = Array[ExtResource(\"kind\")]([%s])" % ", ".join(f'ExtResource("{n}")' for n, _ in KINDS),
              "positions = " + vec([(x, y) for x, y, _, _ in items]),
              "kind_ids = PackedInt32Array(%s)" % ", ".join(str(int(k)) for _, _, k, _ in items),
              "variants = PackedInt32Array(%s)" % ", ".join(str(rng.integers(4)) for _ in items),
              "shades = PackedFloat32Array(%s)" % ", ".join(f"{s:.2f}" for s in shades),
              "solid_ids = PackedInt32Array(%s)" % ", ".join(str(i) for i, item in enumerate(items) if item[3]),
              "outlines = Array[PackedVector2Array]([%s])" % ", ".join(vec(line) for line in outlines),
              "sun_spots = " + vec(spots), ""]
    (ROOT / "data/biomes/forest_layout.tres").write_text("\n".join(lines))


def write_leaf(out):
    """Opadający listek dla cząsteczek: biały, kolor nadaje mu scena."""
    leaf = Image.new("LA", (6, 4))
    for y, row in enumerate(["..aab.", ".aabb.", "aabb..", "b....."]):
        for x, ch in enumerate(row):
            if ch != ".":
                leaf.putpixel((x, y), (255 if ch == "a" else 190, 255))
    leaf.save(out / "leaf.png", optimize=True)


def main():
    outlines = find_outlines()
    layout = place(outlines)
    ground = Ground(layout)
    ground.paint()
    out = ROOT / "assets/forest"
    out.mkdir(parents=True, exist_ok=True)
    ground.image().save(out / "forest_ground.png", optimize=True)
    write_leaf(out)
    write_layout(layout, outlines, find_sun_spots())
    count = [sum(1 for item in layout.items if item[2] == k) for k in range(len(KINDS))]
    print("granice:", [len(o) for o in outlines], "obiekty:", dict(zip([n for n, _ in KINDS], count)))
    return layout, outlines, ground


if __name__ == "__main__":
    main()
