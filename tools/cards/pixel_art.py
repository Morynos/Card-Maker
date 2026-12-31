"""Mały rysownik pixel artu: kształty z krzywych, cieniowanie tonami rampy i konturem 1 px.

Płótno pamięta dla każdego piksela rampę i ton, a nie kolor, więc cień i światło to przesunięcie
o ton i nigdy nie powstają barwy spoza palety. Punkty zapisuje się tekstem "x y, x y!, x y":
krzywa przechodzi przez nie gładko, a `!` oznacza ostry róg. W `tube` trzecia liczba to grubość.
"""

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

SS = 4  # nadpróbkowanie przy liczeniu kształtu
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def parse(text):
    points = []
    for chunk in text.split(","):
        chunk = chunk.strip()
        sharp = chunk.endswith("!")
        points.append(([float(v) for v in chunk.rstrip("!").split()], sharp))
    return points


def curve(text, closed=False, steps=10):
    """Krzywa Catmulla-Roma przez punkty; na ostrych rogach styczna jest zerowana."""
    points = parse(text)
    count = len(points)
    values = np.array([p for p, _ in points])
    out = []
    for i in range(count if closed else count - 1):
        a, b = values[i], values[(i + 1) % count]
        before = values[i - 1] if closed or i > 0 else a
        after = values[(i + 2) % count] if closed or i + 2 < count else b
        ta = (b - before) / 2 if not points[i][1] else (b - a) / 2
        tb = (after - a) / 2 if not points[(i + 1) % count][1] else (b - a) / 2
        for t in np.linspace(0, 1, steps, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append((2 * t3 - 3 * t2 + 1) * a + (t3 - 2 * t2 + t) * ta + (3 * t2 - 2 * t3) * b + (t3 - t2) * tb)
    if not closed:
        out.append(values[-1])
    return np.array(out)


class Art:
    def __init__(self, width, height, ramps):
        self.w, self.h = width, height
        self.names = list(ramps)
        self.ramps = [[tuple(bytes.fromhex(c)) for c in ramp.split()] for ramp in ramps.values()]
        self.ramp = np.zeros((height, width), int)
        self.level = np.zeros((height, width), int)
        self.ys, self.xs = np.mgrid[0:height, 0:width]
        self.dither = np.tile(BAYER, (height // 4 + 1, width // 4 + 1))[:height, :width]

    # Zapis pikseli

    def put(self, mask, ramp, level):
        self.ramp[mask] = self.names.index(ramp)
        level = np.broadcast_to(level, mask.shape)
        self.level[mask] = np.clip(level[mask], 0, len(self.ramps[self.names.index(ramp)]) - 1)

    def shift(self, mask, delta):
        """Przyciemnia albo rozjaśnia to, co już jest narysowane, nie ruszając konturów."""
        tops = np.array([len(r) - 1 for r in self.ramps])[self.ramp]
        moved = np.clip(self.level + delta, 1, tops)
        mask = mask & (self.level > 0)
        self.level[mask] = moved[mask]

    # Maski

    def polygon(self, points):
        image = Image.new("L", (self.w * SS, self.h * SS))
        ImageDraw.Draw(image).polygon([(x * SS, y * SS) for x, y in points], fill=1)
        return np.array(image, bool)

    def area(self, text, closed=True):
        return self.reduce(self.polygon(curve(text, closed)))

    def reduce(self, big):
        return big.reshape(self.h, SS, self.w, SS).mean(axis=(1, 3)) >= 0.5

    def tube_mask(self, text):
        path = curve(text, steps=14)
        image = Image.new("L", (self.w * SS, self.h * SS))
        draw = ImageDraw.Draw(image)
        for (xa, ya, wa), (xb, yb, wb) in zip(path[:-1], path[1:]):
            for t in np.linspace(0, 1, 5):
                x, y, r = xa + (xb - xa) * t, ya + (yb - ya) * t, (wa + (wb - wa) * t) / 2
                draw.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=1)
        return np.array(image, bool)

    # Kształty

    def shape(self, text, ramp, **options):
        return self.solid(self.polygon(curve(text, True)), ramp, **options)

    def tube(self, text, ramp, **options):
        return self.solid(self.tube_mask(text), ramp, **options)

    def solid(self, big, ramp, puff=6.0, light=(-0.55, -0.75), bias=0.0, outline=0, clip=None, dither=0.0, flat=None):
        """Bryła wypukła na `puff` pikseli od brzegu; `outline` to ton konturu albo None."""
        mask = self.reduce(big)
        if clip is not None:
            mask &= clip
        if not mask.any():
            return mask
        top = len(self.ramps[self.names.index(ramp)]) - 1
        if flat is not None:
            level = np.full(mask.shape, flat)
        else:
            depth = ndimage.distance_transform_edt(big) / SS
            dome = np.sqrt(1 - (1 - np.minimum(depth / puff, 1)) ** 2) * puff
            dome = ndimage.gaussian_filter(dome, SS * max(puff / 5, 0.6))
            gy, gx = np.gradient(dome, 1 / SS)
            norm = np.sqrt(gx**2 + gy**2 + 1)
            lit = -(gx * light[0] + gy * light[1]) / norm
            value = 0.5 + 0.42 * lit + bias
            value = value.reshape(self.h, SS, self.w, SS).mean(axis=(1, 3))
            value += (self.dither - 0.5) * dither
            level = 1 + np.clip((value * top).astype(int), 0, top - 1)
        if outline is not None:
            edge = ndimage.binary_dilation(mask) & ~mask
            if clip is not None:
                edge &= clip
            self.put(edge, ramp, outline)
        self.put(mask, ramp, level)
        return mask

    def flame(self, text, ramp, step=1.6, tube=False, base=0):
        """Płomień: bez konturu, tym jaśniejszy, im dalej od brzegu."""
        big = self.tube_mask(text) if tube else self.polygon(curve(text, True))
        mask = self.reduce(big)
        depth = (ndimage.distance_transform_edt(big) / SS).reshape(self.h, SS, self.w, SS).mean(axis=(1, 3))
        self.put(mask, ramp, base + (depth / step).astype(int))
        return mask

    def fade(self, path, cold, hot, start, rise=0.6, **options):
        """Kosmyk, który wzdłuż krzywej przechodzi z rampy `cold` w `hot`, coraz jaśniejszą ku końcowi."""
        mask = self.tube(path, cold, **options)
        points = curve(path, steps=14)
        distance = (self.xs[..., None] + 0.5 - points[:, 0]) ** 2 + (self.ys[..., None] + 0.5 - points[:, 1]) ** 2
        along = distance.argmin(axis=2) / len(points) + (self.dither - 0.5) * 0.07
        lit = self.level - (len(self.ramps[self.names.index(cold)]) - 1) // 2
        top = len(self.ramps[self.names.index(hot)]) - 1
        heat = np.clip((along - start) / rise, 0, 1) * (top - 1)
        self.put(mask & (along >= start), hot, np.maximum(np.round(1 + heat + lit * 0.8).astype(int), 1))
        self.grain(path, mask)
        return mask

    def grain(self, path, mask):
        """Włókna wzdłuż kosmyka: jaśniejsze po stronie światła, ciemniejsze po drugiej."""
        points = curve(path, steps=14)
        step = np.gradient(points[:, :2], axis=0)
        normal = np.stack([-step[:, 1], step[:, 0]], 1) / (np.linalg.norm(step, axis=1)[:, None] + 1e-6)
        for offset, delta in [(-0.24, 1), (0.22, -1)]:
            moved = points[:, :2] + normal * points[:, 2:3] * offset
            wide = points[:, 2] > 4.5
            if wide.sum() > 3:
                self.crease(", ".join(f"{x:.2f} {y:.2f}" for x, y in moved[wide]), delta, mask)

    def bands(self, path, every, delta, mask, bulge=0.25):
        """Poprzeczne pręgi na rurze: pierścienie rogu, zwoje bandaża, sploty warkocza."""
        points = curve(path, steps=14)
        step = np.gradient(points[:, :2], axis=0)
        length = np.linalg.norm(step, axis=1)
        walked = np.cumsum(length)
        for at in np.arange(every, walked[-1], every):
            i = int(np.searchsorted(walked, at))
            i = min(i, len(points) - 1)
            along = step[i] / (length[i] + 1e-6)
            side = np.array([-along[1], along[0]]) * (points[i, 2] / 2 + 0.6)
            center = points[i, :2]
            text = ", ".join(f"{x:.2f} {y:.2f}" for x, y in (center - side, center + along * points[i, 2] * bulge, center + side))
            self.crease(text, delta, mask)

    # Linie i pojedyncze piksele

    def pixels(self, text):
        """Linia grubości 1 px bez schodkowych narożników."""
        path = []
        for x, y in curve(text, steps=40):
            cell = (int(np.floor(x)), int(np.floor(y)))
            if not path or path[-1] != cell:
                path.append(cell)
        clean = []
        for cell in path:
            if len(clean) >= 2:
                (xa, ya), (xb, yb) = clean[-2], clean[-1]
                if abs(cell[0] - xa) == 1 and abs(cell[1] - ya) == 1 and (xb == xa or yb == ya):
                    clean.pop()
            clean.append(cell)
        return clean

    def line_mask(self, text, clip=None):
        mask = np.zeros((self.h, self.w), bool)
        for x, y in self.pixels(text):
            if 0 <= x < self.w and 0 <= y < self.h:
                mask[y, x] = True
        return mask if clip is None else mask & clip

    def line(self, text, ramp, level, clip=None):
        self.put(self.line_mask(text, clip), ramp, level)

    def crease(self, text, delta=-1, clip=None):
        self.shift(self.line_mask(text, clip), delta)

    def strands(self, first, last, count, deltas, clip=None):
        """Pasma między dwiema krzywymi, np. włosy: na przemian jaśniejsze i ciemniejsze."""
        a, b = curve(first, steps=16), curve(last, steps=16)
        grid = np.linspace(0, 1, 40)
        a, b = [np.stack([np.interp(grid, np.linspace(0, 1, len(c)), c[:, k]) for k in (0, 1)], 1) for c in (a, b)]
        for i in range(count):
            t = (i + 0.5) / count
            text = ", ".join(f"{x:.2f} {y:.2f}" for x, y in a * (1 - t) + b * t)
            self.crease(text, deltas[i % len(deltas)], clip)

    def dots(self, text, ramp, level):
        for (x, y), _ in parse(text):
            if 0 <= x < self.w and 0 <= y < self.h:
                self.ramp[int(y), int(x)] = self.names.index(ramp)
                self.level[int(y), int(x)] = level

    def stamp(self, text, x, y, ink, flip=False):
        """Wkleja rysunek ze znaków; `ink` to znak -> (rampa, ton), kropka jest przezroczysta."""
        rows = [row.strip() for row in text.strip().splitlines()]
        for j, row in enumerate(rows):
            for i, mark in enumerate(row[::-1] if flip else row):
                if mark != "." and 0 <= x + i < self.w and 0 <= y + j < self.h:
                    ramp, level = ink[mark]
                    self.ramp[y + j, x + i] = self.names.index(ramp)
                    self.level[y + j, x + i] = level

    # Tło i światło

    def field(self, value, ramp, mask=None):
        """Wypełnia tonami według pola 0..1; przejścia są rozbite rastrem Bayera."""
        top = len(self.ramps[self.names.index(ramp)])
        level = np.clip((value * top + (self.dither - 0.5) * 0.9).astype(int), 0, top - 1)
        self.put(np.ones((self.h, self.w), bool) if mask is None else mask, ramp, level)

    def glow(self, x, y, rx, ry=None):
        """Pole 1..0 gasnące od punktu, do mieszania w `field`."""
        ry = ry or rx
        distance = np.sqrt(((self.xs + 0.5 - x) / rx) ** 2 + ((self.ys + 0.5 - y) / ry) ** 2)
        return np.clip(1 - distance, 0, 1)

    def noise(self, seed, size, stretch=(1.0, 1.0)):
        rng = np.random.default_rng(seed)
        raw = ndimage.gaussian_filter(rng.random((self.h, self.w)), (size * stretch[1], size * stretch[0]), mode="wrap")
        return (raw - raw.min()) / (raw.max() - raw.min())

    def image(self):
        out = np.zeros((self.h, self.w, 3), np.uint8)
        for index, ramp in enumerate(self.ramps):
            mask = self.ramp == index
            out[mask] = np.array(ramp, np.uint8)[self.level[mask]]
        return Image.fromarray(out)
