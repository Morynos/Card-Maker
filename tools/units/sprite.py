"""Rysownik jednostek na planszę: bryły z krzywych, kilka tonów na materiał i kolorowy kontur 1 px.

Współrzędne są względem punktu na ziemi między stopami: x w prawo, y w górę jest ujemne.
Punkty to tekst "x y, x y!, x y" (`!` to ostry róg) albo lista krotek; w `tube` trzecia liczba to grubość.
Płótno pamięta rampę i ton każdego piksela, więc nigdy nie powstają barwy spoza palety.
Ton 0 to kontur materiału: ciemny brąz, fiolet albo granat zamiast czerni.
"""

import math
from contextlib import contextmanager

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

SS = 6  # nadpróbkowanie przy liczeniu kształtu
LIGHT = (-0.55, -0.8)  # z góry, z lewej
CROSS = ndimage.generate_binary_structure(2, 1)
# Progi jasności dla 1, 2, 3 i 4 tonów; środek bryły ma 0.5.
STEPS = {1: (), 2: (0.46,), 3: (0.40, 0.60), 4: (0.34, 0.50, 0.66), 5: (0.30, 0.43, 0.57, 0.70)}


def grid(text: str) -> list[str]:
    return [line.strip() for line in text.strip().splitlines()]


def parse(points) -> tuple[np.ndarray, list[bool]]:
    if not isinstance(points, str):
        return np.array([tuple(map(float, p)) for p in points]), [False] * len(points)
    chunks = [chunk.strip() for chunk in points.split(",")]
    return np.array([[float(v) for v in c.rstrip("!").split()] for c in chunks]), [c.endswith("!") for c in chunks]


def spline(values: np.ndarray, sharp: list[bool], closed: bool, steps=8) -> np.ndarray:
    """Krzywa Catmulla-Roma przez punkty; ostry róg zeruje styczną."""
    count = len(values)
    out = []
    for i in range(count if closed else count - 1):
        a, b = values[i], values[(i + 1) % count]
        before = values[i - 1] if closed or i > 0 else a
        after = values[(i + 2) % count] if closed or i + 2 < count else b
        ta = (b - a) / 2 if sharp[i] else (b - before) / 2
        tb = (b - a) / 2 if sharp[(i + 1) % count] else (after - a) / 2
        for t in np.linspace(0, 1, steps, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append((2 * t3 - 3 * t2 + 1) * a + (t3 - 2 * t2 + t) * ta + (3 * t2 - 2 * t3) * b + (t3 - t2) * tb)
    if not closed:
        out.append(values[-1])
    return np.array(out)


def joint(a, b, first: float, second: float, side=1) -> tuple[float, float]:
    """Kolano albo łokieć między [a] i [b] przy danych długościach kości; [side] wybiera stronę zgięcia."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    reach = max(min(math.hypot(dx, dy), first + second - 0.01), abs(first - second) + 0.01)
    along = (first * first - second * second + reach * reach) / (2 * reach)
    out = math.sqrt(max(first * first - along * along, 0.0)) * side
    length = math.hypot(dx, dy) or 1.0
    ux, uy = dx / length, dy / length
    return a[0] + ux * along - uy * out, a[1] + uy * along + ux * out


class Sprite:
    def __init__(self, size: tuple[int, int], pivot: tuple[int, int], ramps: dict[str, str], glow=(), alpha=None, zoom=1.0):
        """[glow] to rampy bez konturu (ogień, magia), [alpha] to przezroczystość wybranych ramp, [zoom] to skala konstrukcji."""
        self.zoom = zoom
        self.w, self.h = size
        self.pivot = pivot
        self.names = list(ramps)
        self.colors = [[tuple(bytes.fromhex(c)) for c in text.split()] for text in ramps.values()]
        self.glow = {self.names.index(name) for name in glow if name in ramps}
        self.alpha = {self.names.index(name): value for name, value in (alpha or {}).items()}
        self.ramp = np.full((self.h, self.w), -1)
        self.level = np.zeros((self.h, self.w), int)
        self.matrix = np.eye(3)

    # Układ współrzędnych

    @contextmanager
    def move(self, dx=0.0, dy=0.0, turn=0.0, about=(0.0, 0.0), scale=1.0):
        """Przesuwa, obraca (stopnie, dodatnie w prawo) i skaluje wszystko, co rysuje blok."""
        angle = math.radians(turn)
        c, s = math.cos(angle) * scale, math.sin(angle) * scale
        ax, ay = about
        local = np.array([[c, -s, ax - c * ax + s * ay + dx], [s, c, ay - s * ax - c * ay + dy], [0, 0, 1]])
        saved, self.matrix = self.matrix, self.matrix @ local
        try:
            yield self
        finally:
            self.matrix = saved

    def at(self, x: float, y: float) -> tuple[float, float]:
        """Punkt z bieżącego układu w układzie stóp."""
        px, py, _ = self.matrix @ (x, y, 1)
        return float(px), float(py)

    def _place(self, values: np.ndarray) -> np.ndarray:
        out = values.copy()
        out[:, :2] = (values[:, :2] @ self.matrix[:2, :2].T + self.matrix[:2, 2]) * self.zoom + self.pivot
        if values.shape[1] > 2:
            out[:, 2] *= math.sqrt(abs(np.linalg.det(self.matrix[:2, :2]))) * self.zoom
        return out

    # Zapis pikseli

    def _put(self, mask: np.ndarray, ramp: str, level, edge: int | None) -> None:
        index = self.names.index(ramp)
        if edge is not None:
            ring = ndimage.binary_dilation(mask, CROSS) & ~mask & (self.ramp >= 0)
            self.ramp[ring] = index
            self.level[ring] = edge
        self.ramp[mask] = index
        level = np.broadcast_to(level, mask.shape)
        self.level[mask] = np.clip(level[mask], 0, len(self.colors[index]) - 1)

    def shift(self, mask: np.ndarray, delta: int) -> None:
        """Przyciemnia albo rozjaśnia gotowy rysunek o ton, nie ruszając konturów."""
        tops = np.array([len(r) - 1 for r in self.colors])[self.ramp]
        mask = mask & (self.ramp >= 0) & (self.level > 0)
        self.level[mask] = np.clip(self.level + delta, 1, tops)[mask]

    # Bryły

    def _solid(self, draw_shape, box, ramp, tones, puff, bias, slope, edge, clip) -> np.ndarray:
        """Rysuje kształt z siatki nadpróbkowanej; [box] to jego prostokąt w pikselach."""
        x0, y0 = max(int(box[0]) - 2, 0), max(int(box[1]) - 2, 0)
        x1, y1 = min(int(box[2]) + 3, self.w), min(int(box[3]) + 3, self.h)
        full = np.zeros((self.h, self.w), bool)
        if x1 <= x0 or y1 <= y0:
            return full
        w, h = x1 - x0, y1 - y0
        image = Image.new("L", (w * SS, h * SS))
        draw_shape(ImageDraw.Draw(image), x0, y0)
        big = np.array(image, bool)
        mask = big.reshape(h, SS, w, SS).mean(axis=(1, 3)) >= 0.5
        full[y0:y1, x0:x1] = mask
        if clip is not None:
            full &= clip
        if not full.any():
            return full
        tones = (tones,) if isinstance(tones, int) else tones
        level = np.full((self.h, self.w), tones[0])
        if len(tones) > 1:
            depth = ndimage.distance_transform_edt(np.pad(big, SS))[SS:-SS, SS:-SS] / SS
            dome = np.sqrt(1 - (1 - np.minimum(depth / puff, 1)) ** 2) * puff
            dome = ndimage.gaussian_filter(dome, SS * max(puff / 5, 0.5))
            gy, gx = np.gradient(dome, 1 / SS)
            value = 0.5 - 0.42 * (gx * LIGHT[0] + gy * LIGHT[1]) / np.sqrt(gx**2 + gy**2 + 1) + bias
            value = value.reshape(h, SS, w, SS).mean(axis=(1, 3))
            if slope:
                ys, xs = np.mgrid[0:h, 0:w]
                value -= slope * ((xs - w / 2) * 0.55 / w + (ys - h / 2) * 0.8 / h)
            index = np.digitize(value, STEPS[len(tones)])
            level[y0:y1, x0:x1] = self._clean(np.array(tones)[index], mask)
        self._put(full, ramp, level, edge)
        return full

    @staticmethod
    def _clean(level: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Wchłania pojedyncze piksele, żeby plamy tonów były zwarte."""
        level = np.where(mask, level, -1)
        for _ in range(2):
            padded = np.pad(level, 1, constant_values=-1)
            around = np.stack([padded[:-2, 1:-1], padded[2:, 1:-1], padded[1:-1, :-2], padded[1:-1, 2:]])
            lonely = mask & (around != level).all(axis=0) & (around >= 0).any(axis=0)
            for y, x in np.argwhere(lonely):
                values = [v for v in around[:, y, x] if v >= 0]
                level[y, x] = max(set(values), key=values.count)
        return level

    def blob(self, points, ramp: str, tones=(2, 3, 4), puff=4.0, bias=0.0, slope=0.0, edge: int | None = 0, clip=None, smooth=True) -> np.ndarray:
        """Wypukła plama ograniczona krzywą; [puff] to szerokość zaokrąglenia, [slope] ogólny spadek światła."""
        values, sharp = parse(points)
        path = self._place(spline(values, sharp, True) if smooth else values)

        def draw_shape(draw, x0, y0):
            draw.polygon([((x - x0) * SS, (y - y0) * SS) for x, y in path[:, :2]], fill=1)

        return self._solid(draw_shape, (*path.min(0), *path.max(0)), ramp, tones, puff, bias, slope, edge, clip)

    def poly(self, points, ramp: str, tones=(2, 3, 4), **options) -> np.ndarray:
        return self.blob(points, ramp, tones, smooth=False, **options)

    def ball(self, x, y, rx, ry, ramp: str, tones=(2, 3, 4), **options) -> np.ndarray:
        ring = [(x + math.cos(a) * rx, y + math.sin(a) * ry) for a in np.linspace(0, math.tau, 20, endpoint=False)]
        return self.blob(ring, ramp, tones, **({"puff": min(rx, ry)} | options))

    def tube(self, points, ramp: str, tones=(2, 3, 4), puff=None, bias=0.0, slope=0.0, edge: int | None = 0, clip=None, smooth=True) -> np.ndarray:
        """Kończyna, ogon, kosmyk albo kij: łamana o zmiennej grubości."""
        values, sharp = parse(points)
        path = self._place(spline(values, sharp, False) if smooth and len(values) > 2 else values)
        radius = path[:, 2].max() / 2

        def draw_shape(draw, x0, y0):
            for (xa, ya, wa), (xb, yb, wb) in zip(path[:-1], path[1:]):
                count = max(int(math.hypot(xb - xa, yb - ya) * 2), 1) + 1
                for t in np.linspace(0, 1, count):
                    x, y, r = xa + (xb - xa) * t - x0, ya + (yb - ya) * t - y0, (wa + (wb - wa) * t) / 2
                    draw.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=1)

        low, high = path[:, :2].min(0) - radius, path[:, :2].max(0) + radius
        return self._solid(draw_shape, (*low, *high), ramp, tones, puff or max(radius, 1.0), bias, slope, edge, clip)

    def flame(self, x, y, width, height, ramp: str, tones=(1, 2, 3, 4), lick=0.0, turn=0.0) -> None:
        """Płomień z warstw od ciemnej do jasnej; (x, y) to podstawa, [lick] przechyla język."""
        k = lick
        shape = [(-0.30, 0.0), (-0.5, -0.24), (-0.44 + 0.05 * k, -0.52), (-0.24 + 0.12 * k, -0.40), (-0.06 + 0.3 * k, -1.0), (0.16 + 0.12 * k, -0.58), (0.38 + 0.16 * k, -0.74), (0.5, -0.28), (0.28, 0.0)]
        with self.move(x, y, turn=turn):
            for i, tone in enumerate(tones):
                size = 1 - i * 0.78 / len(tones)
                self.blob([(px * width * size, py * height * size - i * 0.35) for px, py in shape], ramp, tone, edge=None)

    def arc(self, x, y, radius, start, end, width, ramp: str, tones=(3, 4), squash=1.0) -> None:
        """Smuga ciosu: sierp od [start] do [end] (stopnie, 0 = w prawo, 90 = w dół), najgrubszy na końcu."""
        for i, tone in enumerate(tones):
            size = 1 - i / len(tones)
            first = start + (end - start) * 0.3 * i
            outer, inner = [], []
            for t in np.linspace(0, 1, 16):
                a = math.radians(first + (end - first) * t)
                thick = width * size * math.sin(min(t * 1.25, 1.0) * math.pi / 2) * (1 if t < 0.9 else 0.6)
                r = radius - i * 0.4
                outer.append((x + math.cos(a) * r, y + math.sin(a) * r * squash))
                inner.append((x + math.cos(a) * (r - thick), y + math.sin(a) * (r - thick) * squash))
            self.blob(outer + inner[::-1], ramp, tone, edge=None, smooth=False)

    # Linie i pojedyncze piksele

    def _cells(self, points) -> list[tuple[int, int]]:
        """Linia grubości 1 px bez schodkowych narożników."""
        values, sharp = parse(points)
        path = []
        for x, y in self._place(spline(values, sharp, False, 24) if len(values) > 2 else np.linspace(values[0], values[-1], 120))[:, :2]:
            cell = (math.floor(x), math.floor(y))
            if not path or path[-1] != cell:
                path.append(cell)
        clean = []
        for cell in path:
            if len(clean) >= 2:
                (xa, ya), (xb, yb) = clean[-2], clean[-1]
                if abs(cell[0] - xa) == 1 and abs(cell[1] - ya) == 1 and (xb == xa or yb == ya):
                    clean.pop()
            clean.append(cell)
        return [(x, y) for x, y in clean if 0 <= x < self.w and 0 <= y < self.h]

    def line(self, points, ramp: str, level: int, clip=None) -> None:
        for x, y in self._cells(points):
            if clip is None or clip[y, x]:
                self.ramp[y, x], self.level[y, x] = self.names.index(ramp), level

    def crease(self, points, delta=-1, clip=None) -> None:
        """Fałda, szew albo połysk: o ton ciemniej lub jaśniej wzdłuż linii."""
        mask = np.zeros((self.h, self.w), bool)
        for x, y in self._cells(points):
            mask[y, x] = True
        self.shift(mask if clip is None else mask & clip, delta)

    def dots(self, points, ramp: str, level: int) -> None:
        for x, y in self._place(parse(points)[0][:, :2] + 0.01):
            px, py = math.floor(x), math.floor(y)
            if 0 <= px < self.w and 0 <= py < self.h:
                self.ramp[py, px], self.level[py, px] = self.names.index(ramp), level

    def stamp(self, text: str, x: float, y: float, ink: dict[str, tuple[str, int]], flip=False) -> None:
        """Rysunek ze znaków od lewego górnego rogu (x, y); kropka jest przezroczysta, a obrót pominięty."""
        px, py = (round(v * self.zoom + p) for v, p in zip(self.at(x, y), self.pivot))
        for j, row in enumerate(grid(text)):
            for i, mark in enumerate(row[::-1] if flip else row):
                if mark != "." and 0 <= px + i < self.w and 0 <= py + j < self.h:
                    ramp, level = ink[mark]
                    self.ramp[py + j, px + i], self.level[py + j, px + i] = self.names.index(ramp), level

    # Gotowy obraz

    def image(self) -> Image.Image:
        """Dodaje zewnętrzny kontur w barwie sąsiedniego materiału i zwraca RGBA."""
        out = np.zeros((self.h, self.w, 4), np.uint8)
        for y, x in np.argwhere(self.ramp >= 0):
            index = self.ramp[y, x]
            out[y, x] = (*self.colors[index][self.level[y, x]], round(255 * self.alpha.get(index, 1.0)))
        solid = np.isin(self.ramp, [-1, *self.glow], invert=True)
        for y, x in np.argwhere(ndimage.binary_dilation(solid, CROSS) & (self.ramp < 0)):
            # Od strony światła kontur jest odrobinę jaśniejszy, od cienia pełny.
            for dy, dx, lift in ((-1, 0, 0.0), (0, -1, 0.0), (0, 1, 0.35), (1, 0, 0.35)):
                if 0 <= y + dy < self.h and 0 <= x + dx < self.w and solid[y + dy, x + dx]:
                    dark, soft = self.colors[self.ramp[y + dy, x + dx]][:2]
                    out[y, x] = (*(round(a + (b - a) * lift) for a, b in zip(dark, soft)), 255)
                    break
        return Image.fromarray(out)
