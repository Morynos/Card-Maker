#!/usr/bin/env python3
"""Generuje podłogę i ściany pokoju alchemika oraz ikonki stref interakcji.

Każdy piksel to promień rzucony tą samą kamerą co w SpriteKiln (izometria 2:1, pitch 30 stopni),
a kolory pochodzą wyłącznie z art/specs/palettes/workshop.yaml, więc pokój ma tę samą paletę
i wielkość pikseli co postać i sprzęty.

Układ: u rośnie w prawo-dół ekranu, v w lewo-dół, h w górę; 1 kafel = 48x24 px (jak src/room/iso_grid.gd).

    uv run --with numpy --with pillow --with pyyaml tools/room/generate_room.py
"""

from pathlib import Path

import numpy as np
import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/room"
RAMPS = yaml.safe_load((ROOT / "art/specs/palettes/workshop.yaml").read_text())["ramps"]
NAMES = list(RAMPS)
ID = {name: i for i, name in enumerate(NAMES)}
PALETTE = np.zeros((len(NAMES), 6, 3), np.uint8)
for i, name in enumerate(NAMES):
    for j in range(6):
        c = RAMPS[name][min(j, len(RAMPS[name]) - 1)].lstrip("#")
        PALETTE[i, j] = [int(c[k : k + 2], 16) for k in (0, 2, 4)]

SIZE = 12.0  # bok podłogi w kaflach (WorkshopRoom.ROOM_SIZE)
WALL_H = 3.05
THICK = 0.34
SILL = 0.34  # wysokość przedniej belki
BASE = 0.62  # głębokość fundamentu
TILE_X, TILE_Y = 24.0, 12.0
PX_H = np.cos(np.radians(30)) / 0.0294628  # px na jednostkę wysokości

W, H = 604, 424
ORIGIN = (302, 104)  # piksel obrazu, w którym leży tylny róg podłogi (0, 0)

# Położenie stałych elementów w kaflach; sprzęty stoją w scenes/room/workshop_room.tscn.
DOOR = 8.4  # środek drzwi na prawej ścianie
WINDOWS = (2.2, 10.85)  # środki okien na prawej ścianie
PLANKS = (7.2, 3.2)  # róg drewnianej podłogi
ALCOVE = 9.45  # od tej belki deski sięgają prawej ściany: kąt z łóżkiem
RUG = (9.6, 7.6)

# Światła: (u, v, h, zasięg, siła w tonach)
LIGHTS = [
    (1.6, 6.5, 0.5, 3.4, 1.5),  # palenisko pod okapem komina
    (7.0, 0.4, 2.3, 2.6, 1.3),  # kinkiet przy drzwiach
    (4.4, 2.5, 1.2, 2.4, 0.9),  # lampion na stole
    (WINDOWS[1] - 0.25, 2.2, 0.0, 1.8, 0.9),  # światło z okna
    (WINDOWS[0] - 0.25, 1.6, 0.0, 1.8, 0.7),
]

rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:H, 0:W]
SX = xx + 0.5 - ORIGIN[0]
SY = yy + 0.5 - ORIGIN[1]


def hash01(*keys):
    """Powtarzalny szum 0..1 dla całkowitych kluczy."""
    acc = np.zeros(np.broadcast(*keys).shape)
    for k, m in zip(keys, (127.1, 311.7, 74.7)):
        acc = acc + np.asarray(k, float) * m
    return np.abs(np.sin(acc) * 43758.5453) % 1.0


def light_at(u, v, h):
    """Rozjaśnienie w tonach rampy."""
    total = np.full(np.shape(u), -0.45)
    for lu, lv, lh, reach, power in LIGHTS:
        d = np.sqrt((u - lu) ** 2 + (v - lv) ** 2 + (h - lh) ** 2) / reach
        total += power * np.clip(1.25 - d, 0, 1)
    return total


class Canvas:
    def __init__(self):
        self.t = np.full((H, W), -np.inf)
        self.obj = np.full((H, W), -1)
        self.ramp = np.zeros((H, W), int)
        self.tone = np.zeros((H, W))
        self.count = 0

    def box(self, u0, u1, v0, v1, h0, h1, shade):
        """Prostopadłościan; `shade(face, u, v, h)` zwraca (rampa, ton) dla widocznych punktów."""
        # u + v = (SY + PX_H*h)/TILE_Y, u - v = SX/TILE_X; im większe h na promieniu, tym bliżej kamery.
        k = PX_H / TILE_Y / 2
        cu = (SY / TILE_Y + SX / TILE_X) / 2
        cv = (SY / TILE_Y - SX / TILE_X) / 2
        far = np.stack([(u1 - cu) / k, (v1 - cv) / k, np.full(cu.shape, h1)])
        near = np.maximum.reduce([(u0 - cu) / k, (v0 - cv) / k, np.full(cu.shape, h0)])
        hit_h = far.min(0)
        face = far.argmin(0)
        mask = (hit_h > near) & (hit_h > self.t)
        if not mask.any():
            return
        h = hit_h[mask]
        u = cu[mask] + k * h
        v = cv[mask] + k * h
        ramp, tone = np.zeros(h.shape, int), np.zeros(h.shape)
        for f, key in enumerate("uvt"):
            m = face[mask] == f
            if m.any():
                r, t = shade(key, u[m], v[m], h[m])
                ramp[m], tone[m] = r, t
        self.count += 1
        self.t[mask], self.obj[mask] = h, self.count * 3 + face[mask]
        self.ramp[mask], self.tone[mask] = ramp, tone

    def stamp(self, x, y, rows, colors):
        """Mały rysunek ASCII; (x, y) to środek dolnej krawędzi w pikselach świata."""
        x0 = int(round(x + ORIGIN[0] - len(rows[0]) / 2))
        y0 = int(round(y + ORIGIN[1] - len(rows)))
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in colors and 0 <= y0 + j < H and 0 <= x0 + i < W:
                    name, tone = colors[ch]
                    self.ramp[y0 + j, x0 + i], self.tone[y0 + j, x0 + i] = ID[name], tone
                    self.obj[y0 + j, x0 + i] = 100000

    def image(self):
        solid = self.obj >= 0
        tone = np.clip(np.floor(self.tone + 0.5), 0, 5).astype(int)
        # Linie: obrys sylwetki najciemniejszym tonem, krawędzie brył tonem 1.
        padded = np.pad(self.obj, 1, constant_values=-1)
        around = [padded[1:-1, :-2], padded[1:-1, 2:], padded[:-2, 1:-1], padded[2:, 1:-1]]
        outline = solid & np.any([a < 0 for a in around], axis=0)
        depth = np.pad(np.where(solid, self.t, -9), 1, constant_values=-9)
        behind = solid & (self.obj < 100000)
        for a, d in ((padded[1:-1, 2:], depth[1:-1, 2:]), (padded[2:, 1:-1], depth[2:, 1:-1])):
            edge = behind & (a >= 0) & (a < 100000) & (a // 3 != self.obj // 3) & (d - self.t > 0.12)
            tone[edge] = np.minimum(tone[edge], 1)
        tone[outline] = 0
        rgba = np.zeros((H, W, 4), np.uint8)
        rgba[..., :3] = PALETTE[self.ramp, tone]
        rgba[..., 3] = np.where(solid, 255, 0)
        return Image.fromarray(rgba)


# ---------------------------------------------------------------- materiały


def cobbles(u, v, cell, seed):
    """Kamienie (Voronoi): (jasność kamienia 0..1, odległość od spoiny, u i v środka)."""
    gu, gv = np.floor(u / cell), np.floor(v / cell)
    best = np.full(u.shape, 9.0)
    second = np.full(u.shape, 9.0)
    cu, cv = np.zeros(u.shape), np.zeros(u.shape)
    tint = np.zeros(u.shape)
    for du in (-1, 0, 1):
        for dv in (-1, 0, 1):
            a, b = gu + du, gv + dv
            pu = (a + 0.5 + 0.62 * (hash01(a, b, seed) - 0.5)) * cell
            pv = (b + 0.5 + 0.62 * (hash01(a, b, seed + 5) - 0.5)) * cell
            # Metryka między kołem a kwadratem daje obłe, brukowe kamienie.
            x, y = np.abs(u - pu), np.abs(v - pv)
            d = 0.55 * np.hypot(x, y) + 0.45 * np.maximum(x, y)
            closer = d < best
            second = np.where(closer, best, np.minimum(second, d))
            tint = np.where(closer, hash01(a, b, seed + 9), tint)
            cu, cv = np.where(closer, pu, cu), np.where(closer, pv, cv)
            best = np.where(closer, d, best)
    return tint, second - best, cu, cv


def wood_tone(along, across, plank, seed, base, length=2.6):
    """Deski: ton z rysunkiem słojów, szczelinami i łączeniami."""
    row = np.floor(across / plank)
    pos = across / plank - row
    shift = hash01(row, seed) * length
    piece = np.floor((along + shift) / length)
    joint = (along + shift) / length - piece
    tone = base + 0.8 * (hash01(row, piece, seed) - 0.5)
    grain = hash01(np.floor(along * 2.2 + 3 * hash01(row, seed + 2)), np.floor(across * 24), seed + 1)
    tone = tone - 0.75 * (grain > 0.86)
    tone = np.where(pos * plank < 0.034, 1.0, tone)
    return np.where(joint * length < 0.034, 1.0, tone)


def floor(face, u, v, h):
    tint, gap, cu, cv = cobbles(u, v, 0.72, 3)
    # Światło liczone na środku kamienia: cały kamień ma jeden ton, jak w ręcznym pixel arcie.
    tone = 2.8 + 1.1 * (tint - 0.5) + light_at(cu, cv, 0)
    tone = tone + 0.7 * ((gap < 0.13) & ((u - cu) + (v - cv) < -0.12))  # jasna krawędź od światła
    tone = np.where(gap < 0.055, 1.0 + 0.35 * light_at(u, v, 0), tone)
    ramp = np.full(u.shape, ID["floor"])
    moss = (gap < 0.05) & (hash01(np.floor(u * 2.6), np.floor(v * 2.6), 4) > 0.94)
    ramp, tone = np.where(moss, ID["leaf"], ramp), np.where(moss, 1.6, tone)

    pu, pv = PLANKS
    # Odległość w głąb desek; podłoga ma kształt litery L, więc liczy się bliższy z dwóch brzegów.
    main = np.minimum(u - pu, v - pv)
    inner = np.maximum(main, u - ALCOVE)
    planks = inner > 0
    edge = planks & (inner < 0.25)
    along_u = (u < ALCOVE + 0.25) & (v - pv < u - pu)  # listwa wzdłuż u, inaczej wzdłuż v
    wood = wood_tone(v, u, 0.42, 11, 2.75) + 0.8 * light_at(u, v, 0)
    along_u &= v > pv
    border = wood_tone(np.where(along_u, u, v), np.where(along_u, v, u), 9, 5, 3.2)
    ramp = np.where(planks, ID["wood"], ramp)
    tone = np.where(planks, np.where(edge, border, wood), tone)
    tone = np.where(planks & (np.abs(inner - 0.25) < 0.022), 1, tone)

    # Pleciony dywan
    r = np.hypot(u - RUG[0], v - RUG[1])
    ring = np.floor(r / 0.145)
    rug = r < 1.9
    red = np.isin(ring, (2, 6, 9, 11))
    braid = hash01(np.floor(np.arctan2(u - RUG[0], v - RUG[1]) * (ring + 1) * 1.6), ring, 2) > 0.5
    ramp = np.where(rug, np.where(red, ID["cloth_red"], ID["burlap"]), ramp)
    tone = np.where(rug, np.where(red, 2.4, 3.1) + 0.8 * (braid - 0.5) + 0.6 * light_at(u, v, 0), tone)
    tone = np.where(rug & (r > 1.85), 1, tone)

    # Wycieraczka przed drzwiami
    mat = (np.abs(u - DOOR) < 0.62) & (np.abs(v - 0.78) < 0.34)
    rim = (np.abs(u - DOOR) > 0.54) | (np.abs(v - 0.78) > 0.26)
    weave = (np.floor(u * 14) + np.floor(v * 14)) % 2
    ramp = np.where(mat, ID["burlap"], ramp)
    tone = np.where(mat, np.where(rim, 1.6, 2.6 + 0.7 * weave), tone)

    # Plamy światła z witraży
    for center in WINDOWS:
        beam = (np.abs(u - center + 0.2 - 0.18 * (v - 1.6)) < 0.36) & (v > 1.35) & (v < 2.35)
        tone = np.where(beam & ~rug, np.maximum(tone + 0.9, 3), tone)

    wall_ao = np.minimum(u, v)
    return ramp, tone - 0.9 * (wall_ao < 0.16) * ~mat


def foundation(face, u, v, h):
    a = u if face == "v" else v
    if face == "t":
        tint, gap, _, _ = cobbles(u, v, 0.4, 21)
        return ID["stone"], np.where(gap < 0.05, 1, 3 + 1.4 * (tint - 0.5))
    tint, gap, _, ch = cobbles(a * 0.9, h * 1.25 + 4, 0.36, 21)
    dark = 0.7 if face == "u" else 0.0
    stone = (ch - 4) / 1.25
    is_stone = (stone > -0.2) | (stone < -0.42) | (tint > 0.75)
    tone = np.where(is_stone, 2.9 + 1.3 * (tint - 0.5) - dark, 1.4 + 0.8 * (tint > 0.4) - 0.3 * dark)
    ramp = np.where(is_stone, ID["stone"], ID["wood"])
    return ramp, np.where(is_stone & (gap < 0.05), 1, tone)


def beam(seed, base=3.0):
    """Belka: słoje biegną wzdłuż najdłuższej krawędzi widocznej ściany."""

    def shade(face, u, v, h):
        spans = {"u": np.ptp(u), "v": np.ptp(v), "h": np.ptp(h)}
        axes = {"u": ("v", "h"), "v": ("u", "h"), "t": ("u", "v")}[face]
        along, across = sorted(axes, key=lambda k: -spans[k])
        c = {"u": u, "v": v, "h": h}
        tone = base + {"t": 1.1, "v": 0.2, "u": -0.6}[face]
        grain = hash01(np.floor(c[along] * 2.0), np.floor(c[across] * 26), seed)
        return ID["wood"], tone - 0.8 * (grain > 0.82) + 0.45 * light_at(u, v, h)

    return shade


def cap(face, u, v, h):
    a = u + v
    block = np.floor(a / 0.62)
    tone = 3.0 + 1.0 * (hash01(block, 3) - 0.5) + {"t": 0.9, "v": 0, "u": -0.8}[face]
    return ID["stone"], np.where(a / 0.62 - block < 0.06, 1, tone)


def wall(side):
    """Ściana: tynk u góry, boazeria do wysokości 1.0. `side`: lewa (u = 0) albo prawa (v = 0)."""

    def shade(face, u, v, h):
        if (side == "left") != (face == "u"):
            return foundation(face, u, v, h - 1.0) if face != "t" else cap(face, u, v, h)
        a = v if side == "left" else u
        dark = 0.55 if side == "left" else 0.0
        glow = light_at(u, v, h)
        # Tynk: duże plamy, kilka pęknięć i przetarcia
        blotch = np.sin(a * 2.1 + 1.7 * np.sin(h * 1.9)) * np.sin(h * 2.7 + 0.8 * np.sin(a * 1.3))
        tone = 3.0 - dark + 0.45 * blotch + 0.75 * glow
        tint, gap, _, _ = cobbles(a, h, 1.35, 31 if side == "left" else 37)
        crack = (gap < 0.03) & (hash01(np.floor(a * 1.1), np.floor(h * 1.6), 8) > 0.62)
        ramp = np.full(a.shape, ID["plaster"])
        tone = np.where(crack, tone - 1.1, tone)
        # Boazeria z pionowych desek
        wain = h < 1.0
        w = wood_tone(h + 9, a, 0.3, 17, 2.35 - dark, 9) + 0.55 * glow
        ramp, tone = np.where(wain, ID["wood"], ramp), np.where(wain, w, tone)
        if side == "right":
            for center in WINDOWS:
                ramp, tone = window(a, h, ramp, tone, center)
        else:
            ramp, tone = notes(a, h, ramp, tone)
        return ramp, np.where(h > WALL_H - 0.32, tone - 0.5, tone)

    return shade


def arch(a, h, center, half, bottom, spring):
    """Odległość ze znakiem od łukowego otworu (ujemna wewnątrz)."""
    x = np.abs(a - center)
    straight = np.maximum(x - half, bottom - h)
    return np.where(h > spring, np.hypot(x, h - spring) - half, straight)


def window(a, h, ramp, tone, center):
    d = arch(a, h, center, 0.4, 1.22, 1.85)
    frame = (d >= 0) & (d < 0.15)
    glass = d < 0
    ang = np.floor(np.arctan2(h - 1.85, a - center) * 4) + np.floor(h * 4)
    ramp = np.where(frame, ID["stone"], ramp)
    tone = np.where(frame, 3.6 + 0.9 * (hash01(ang, 5) - 0.5) - 1.6 * (d > 0.115), tone)
    p, q = (a + h) / 0.27, (a - h) / 0.27
    fp, fq = p - np.floor(p), q - np.floor(q)
    pick = np.floor(hash01(np.floor(p), np.floor(q), 6) * 5).astype(int)
    colors = np.array([ID["teal"], ID["violet"], ID["brew"], ID["cloth_blue"], ID["amber"]])[pick]
    lead = (fp < 0.15) | (fq < 0.15)
    ramp = np.where(glass, np.where(lead, ID["iron"], colors), ramp)
    tone = np.where(glass, np.where(lead, 2, 3.6 + (hash01(np.floor(q), np.floor(p), 2) > 0.6)), tone)
    return ramp, tone


def notes(a, h, ramp, tone):
    """Kartki z notatkami przypięte nad stołem."""
    for center, y, hw, hh in ((3.45, 1.95, 0.16, 0.22), (3.9, 1.6, 0.13, 0.16), (3.98, 2.2, 0.12, 0.15)):
        inside = (np.abs(a - center) < hw) & (np.abs(h - y) < hh)
        line = ((h - y + hh) % 0.1 < 0.036) & (np.abs(a - center) < hw - 0.05)
        ramp = np.where(inside, ID["paper"], ramp)
        tone = np.where(inside, np.where(line, 1.6, 3.6), tone)
    return ramp, tone


# ---------------------------------------------------------------- rysunki na ścianach

BOTTLE = [
    "..cc..",
    "..oo..",
    "..++..",
    ".o++o.",
    "oL+++o",
    "oLmmmo",
    "ommmdo",
    ".oooo.",
]
VIAL = [
    ".cc.",
    ".cc.",
    "o++o",
    "oL+o",
    "oLmo",
    "ommo",
    "omdo",
    "oddo",
    ".oo.",
]
BOOKS = [
    "aa.bb.....",
    "aabbbcc...",
    "aAbbBcc.dd",
    "aAbbBcCddd",
    "aabbbcCdDd",
    "aAbbBccdDd",
    "aabbbccddd",
]
HERB = [
    "....s....",
    "....s....",
    "...sss...",
    "...TsT...",
    "...sss...",
    "..msLsm..",
    "..Lm.mL..",
    ".mLmdLmd.",
    ".Lm.m.Ld.",
    "mL.LmL.md",
    "Lmdm.mdLm",
    "md.LmL.md",
    ".Lmd.mdm.",
    ".md.L.md.",
    "..d.m.d..",
    "....d....",
]
PLANT = [
    "....s....",
    "...s.s...",
    "...s.s...",
    "..s...s..",
    ".mLs.sLm.",
    "mLmLmLmLd",
    "LmdmLmdmd",
    "mdpppppdm",
    "d.pPPPp.d",
    "m..PPp..m",
    "d..ppp..d",
    ".........",
]


def draw(canvas, left):
    def at(a, h, out=0.0):
        u, v = (out, a) if left else (a, out)
        return (u - v) * TILE_X, (u + v) * TILE_Y - h * PX_H

    if not left:
        x, y = at(SIZE - 0.25, 1.05, 0.25)
        canvas.stamp(x - 2, y, PLANT, {"s": ("burlap", 2), "L": ("leaf", 4), "m": ("leaf", 3), "d": ("leaf", 2),
                                       "p": ("cloth_red", 2), "P": ("cloth_red", 3)})
        return
    # Zioła suszące się na sznurze
    kinds = [("leaf", 0), ("burlap", 0), ("leaf", 1), ("amber", -1), ("leaf", 0)]
    for start, end, count in ((0.7, 4.6, 5), (8.2, 11.6, 4)):
        for i in range(161):
            t = i / 160
            x, y = at(start + (end - start) * t, 2.62 - 0.9 * t * (1 - t) * 0.5, 0.1)
            canvas.stamp(x, y, ["s"], {"s": ("burlap", 1)})
        for i in range(count):
            t = (i + 0.5) / count
            name, off = kinds[(i + (start > 6)) % len(kinds)]
            x, y = at(start + (end - start) * t, 2.62 - 0.9 * t * (1 - t) * 0.5, 0.12)
            colors = {"s": ("burlap", 2), "T": ("burlap", 4), "L": (name, 4 + off), "m": (name, 3 + off), "d": (name, 2 + off)}
            canvas.stamp(x, y + 14, HERB, colors)


def shelf_items(canvas, a0, h, items):
    for i, item in enumerate(items):
        a = a0 + 0.4 * i
        x, y = (0.17 - a) * TILE_X, (0.17 + a) * TILE_Y - h * PX_H
        if item == "books":
            canvas.stamp(x, y + 1, BOOKS, {"a": ("cloth_red", 2), "A": ("brass", 3), "b": ("cloth_blue", 2), "B": ("brass", 3),
                                       "c": ("leaf", 2), "C": ("brass", 3), "d": ("violet", 1), "D": ("brass", 3)})
            continue
        shape = VIAL if item.endswith("!") else BOTTLE
        name = item.rstrip("!")
        canvas.stamp(x, y + 1, shape, {"c": ("wood", 4), "o": (name, 1), "+": ("teal", 4), "L": (name, 5), "m": (name, 3), "d": (name, 2)})


def build():
    back = Canvas()
    end = SIZE + 0.26
    back.box(-THICK, end, -THICK, end, -BASE, 0.0, lambda f, u, v, h: floor(f, u, v, h) if f == "t" else foundation(f, u, v, h))
    back.box(-THICK, 0, -THICK, end, 0, WALL_H, wall("left"))
    back.box(-THICK, end, -THICK, 0, 0, WALL_H, wall("right"))
    # Mur zewnętrzny widoczny jako kamienna korona ścian
    back.box(-THICK - 0.05, 0.0, -THICK, end + 0.03, WALL_H, WALL_H + 0.17, cap)
    back.box(-THICK, end + 0.03, -THICK - 0.05, 0.0, WALL_H, WALL_H + 0.17, cap)
    # Belki szachulca
    d, w = 0.09, 0.1
    for i, (h0, h1) in enumerate(((WALL_H - 0.24, WALL_H), (0.98, 1.1), (0.0, 0.12))):
        back.box(0, d, 0, end, h0, h1, beam(40 + i))
        back.box(0, end, 0, d, h0, h1, beam(50 + i))
    back.box(0, d - 0.02, 0, end, 2.28, 2.4, beam(47))
    for i, a in enumerate((4.75, 7.95, SIZE + 0.1)):
        back.box(0, d + 0.03, a - w, a + w, 0, WALL_H, beam(60 + i, 3.2))
    for i, a in enumerate((4.5, 9.45, SIZE + 0.1)):
        back.box(a - w, a + w, 0, d + 0.03, 0, WALL_H, beam(70 + i, 3.2))
    back.box(0, 0.17, 0, 0.17, 0, WALL_H, beam(80, 3.0))
    # Półki po obu stronach kominka
    for a0, a1, hs in ((0.75, 2.75, (1.42, 1.98)), (8.4, 11.2, (1.36, 1.92))):
        for i, h in enumerate(hs):
            back.box(0, 0.32, a0, a1, h, h + 0.06, beam(90 + i, 3.4))
    draw(back, True)
    draw(back, False)
    shelf_items(back, 0.95, 2.04, ["books", "books", "amber", "teal!", "books"])
    shelf_items(back, 0.95, 1.48, ["cloth_red", "teal", "violet!", "books", "brew"])
    shelf_items(back, 8.6, 1.98, ["violet", "brew", "amber!", "teal", "books", "books", "violet!"])
    shelf_items(back, 8.6, 1.42, ["amber", "cloth_red!", "books", "teal", "brew!", "amber", "violet"])

    # Przednie progi zasłaniają nogi, więc są osobną warstwą nad Y-sortem.
    front = Canvas()
    front.box(-0.0, end, SIZE, end, 0, SILL, beam(101, 2.9))
    front.box(SIZE, end, -0.0, end, 0, SILL, beam(102, 2.9))
    front.box(SIZE - 0.06, end + 0.05, SIZE - 0.06, end + 0.05, 0, SILL + 0.1, beam(103, 3.4))
    OUT.mkdir(parents=True, exist_ok=True)
    back.image().save(OUT / "room_back.png", optimize=True)
    front.image().save(OUT / "room_front.png", optimize=True)


# ---------------------------------------------------------------- ikonki stref

ICONS = {
    "cauldron": (
        [
            "................",
            ".....G...L......",
            "...L...G........",
            "......G...G.....",
            "..kkkkkkkkkkkk..",
            ".kLGGGGGGGGGGk..",
            "..kiiiiiiiiiik..",
            "..kjiiiiiiiiik..",
            ".kjiiiiiiiiiiik.",
            ".kjiiiiiiiiiiik.",
            ".kiiiiiiiiiiihk.",
            "..kiiiiiiiiihk..",
            "...kkhhhhhkk....",
            "...k..kkk..k....",
            "................",
        ],
        {"k": ("iron", 0), "i": ("iron", 3), "j": ("iron", 5), "h": ("iron", 2), "G": ("brew", 3), "L": ("brew", 4)},
    ),
    "deck": (
        [
            "................",
            "...kkkkkk.......",
            "..kbbbbbbk......",
            "..kbkkkkkkkk....",
            "..kbkpppppppk...",
            "..kbkpvvvvvpk...",
            "..kbkpvvavvpk...",
            "..kbkpvaaavpk...",
            "..kbkpvvavvpk...",
            "..kbkpvvvvvpk...",
            "...kkpvvvvvpk...",
            "....kpppppppk...",
            ".....kkkkkkk....",
            "................",
            "................",
        ],
        {"k": ("wood", 0), "b": ("cloth_blue", 3), "p": ("paper", 4), "v": ("violet", 2), "a": ("amber", 4)},
    ),
    "supplies": (
        [
            "................",
            "....g..G..g.....",
            "...gG.gGg.Gg....",
            "....GgGgGgG.....",
            "...kkkkkkkkk....",
            "...kBBbbbbdk....",
            "....kkkkkkk.....",
            "...kBbbbbbdk....",
            "..kBBbbbbbbdk...",
            "..kBbbbbbbbdk...",
            "..kBbbbbbbddk...",
            "..kbbbbbbdddk...",
            "...kkkkkkkkk....",
            "................",
            "................",
        ],
        {"k": ("burlap", 0), "B": ("burlap", 5), "b": ("burlap", 4), "d": ("burlap", 2), "g": ("leaf", 2), "G": ("leaf", 4)},
    ),
    "bed": (
        [
            "................",
            "................",
            "..k.............",
            ".kwk............",
            ".kwk............",
            ".kwk.kkk........",
            ".kwkkpPPkkkkk...",
            ".kwkpPPPkbbbbk..",
            ".kwkkkkkbBBBbbk.",
            ".kwbbbbbbbbbbbk.",
            ".kwwwwwwwwwwwwk.",
            ".kdddddddddddwk.",
            ".kwkkkkkkkkkkwk.",
            ".kwk........kwk.",
            "..k..........k..",
        ],
        {"k": ("wood", 0), "w": ("wood", 4), "d": ("wood", 2), "p": ("paper", 2), "P": ("paper", 3),
         "b": ("cloth_blue", 2), "B": ("cloth_blue", 3)},
    ),
    "exit": (
        [
            "................",
            ".....kkkkkk.....",
            "....kffffffk....",
            "...kfwwwwwwfk...",
            "..kfwdwwdwwwfk..",
            "..kfiiiiiwwwfk..",
            "..kfwdwwdwwwfk..",
            "..kfwdwwdwwwfk..",
            "..kfwdwwdwaafk..",
            "..kfwdwwdwaafk..",
            "..kfiiiiiwwwfk..",
            "..kfwdwwdwwwfk..",
            "..kfwdwwdwwwfk..",
            "..kkkkkkkkkkkk..",
            "................",
        ],
        {"k": ("wood", 0), "f": ("wood", 5), "w": ("wood", 3), "d": ("wood", 2), "i": ("iron", 4), "a": ("brass", 4)},
    ),
}


def icons():
    """Ikonka na pergaminowym dymku 22x24 px z ogonkiem u dołu."""
    for name, (rows, colors) in ICONS.items():
        img = Image.new("RGBA", (22, 24))
        px = img.load()

        def put(x, y, ramp, tone):
            px[x, y] = (*(int(c) for c in PALETTE[ID[ramp], tone]), 255)

        for y in range(20):
            for x in range(22):
                corner = min(x, 21 - x) + min(y, 19 - y)
                if corner < 2:
                    continue
                edge = corner == 2 or x in (0, 21) or y in (0, 19)
                put(x, y, "wood" if edge else "paper", 0 if edge else (5 if y < 3 else 4 if y < 16 else 3))
        for y, (x0, x1) in enumerate(((8, 13), (9, 12), (10, 11)), start=19):
            for x in range(x0, x1 + 1):
                put(x, y, "wood" if x in (x0, x1) else "paper", 0 if x in (x0, x1) else 3)
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch in colors:
                    put(x + 3, y + 3, *colors[ch])
        img.save(OUT / f"icon_{name}.png", optimize=True)


# Ikonki pory dnia do HUD-u, bez dymka.
PHASE_ICONS = {
    "day": [
        "........a.......",
        "..a.....a....a..",
        "...a........a...",
        "......oooo......",
        "....ooAAAAoo....",
        "....oAWWAAAo....",
        "...oAWWAAAAao...",
        "aa.oAWAAAAAao...",
        "...oAAAAAAAao.aa",
        "...oAAAAAAaao...",
        "....oAAAAaao....",
        "....ooaaaaoo....",
        "......oooo......",
        "...a........a...",
        "..a....a.....a..",
        ".......a........",
    ],
    "night": [
        "................",
        "......oooo......",
        "....oolLLo......",
        "...olLLoo...s...",
        "..olLLo....sWs..",
        "..olLo......s...",
        ".olLLo..........",
        ".olLLo..........",
        ".olLLo.......s..",
        ".olLLLo.........",
        "..olLLLo....oo..",
        "..olLLLLoooolo..",
        "...olLLLLLLlo...",
        "....oollllloo...",
        "......ooooo.....",
        "................",
    ],
}
PHASE_COLORS = {
    "a": ("amber", 3), "A": ("amber", 4), "W": ("amber", 5), "o": ("wood", 0),
    "l": ("trim", 3), "L": ("trim", 4), "s": ("teal", 4),
}


def phase_icons():
    for name, rows in PHASE_ICONS.items():
        img = Image.new("RGBA", (16, 16))
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch in PHASE_COLORS:
                    ramp, tone = PHASE_COLORS[ch]
                    img.putpixel((x, y), (*(int(c) for c in PALETTE[ID[ramp], tone]), 255))
        img.save(OUT / f"phase_{name}.png", optimize=True)


if __name__ == "__main__":
    build()
    icons()
    phase_icons()
