"""Mały rysownik postaci na planszę walki: siatki znaków, kończyny i błony z konturem 1 px.

Współrzędne są względem punktu na ziemi między stopami: x w prawo, y w górę jest ujemne.
Kolor to zawsze (rampa, ton); ton 0 to kontur danego materiału, więc kontur jest kolorowy.
"""

import numpy as np
from PIL import Image, ImageDraw


def grid(text: str) -> list[str]:
    return [line.strip() for line in text.strip().splitlines()]


class Figure:
    def __init__(self, size: tuple[int, int], pivot: tuple[int, int], ramps: dict[str, list[str]]):
        self.w, self.h = size
        self.pivot = pivot
        self.ramps = {name: [tuple(bytes.fromhex(c)) + (255,) for c in ramp] for name, ramp in ramps.items()}
        self.image = Image.new("RGBA", size)

    def color(self, ramp: str, tone: int):
        colors = self.ramps[ramp]
        return colors[max(0, min(tone, len(colors) - 1))]

    def put(self, x: float, y: float, ramp: str, tone: int) -> None:
        px, py = int(np.floor(x)) + self.pivot[0], int(np.floor(y)) + self.pivot[1]
        if 0 <= px < self.w and 0 <= py < self.h:
            self.image.putpixel((px, py), self.color(ramp, tone))

    def dots(self, points: list[tuple[int, int]], ramp: str, tone: int) -> None:
        for x, y in points:
            self.put(x, y, ramp, tone)

    def stamp(self, art: list[str], x: int, y: int, ink: dict[str, tuple[str, int]], flip=False) -> None:
        """(x, y) to lewy górny róg siatki; kropka jest przezroczysta."""
        for j, line in enumerate(art):
            for i, mark in enumerate(line[::-1] if flip else line):
                if mark != ".":
                    self.put(x + i, y + j, *ink[mark])

    def _mask(self, draw_shape) -> np.ndarray:
        image = Image.new("L", (self.w, self.h))
        draw_shape(ImageDraw.Draw(image))
        return np.array(image, bool)

    def _paint(self, mask: np.ndarray, ramp: str, tones: np.ndarray, outline: int | None) -> None:
        if outline is not None:
            edge = np.zeros_like(mask)
            edge[1:] |= mask[:-1]
            edge[:-1] |= mask[1:]
            edge[:, 1:] |= mask[:, :-1]
            edge[:, :-1] |= mask[:, 1:]
            for py, px in np.argwhere(edge & ~mask):
                self.image.putpixel((int(px), int(py)), self.color(ramp, outline))
        for py, px in np.argwhere(mask):
            self.image.putpixel((int(px), int(py)), self.color(ramp, int(tones[py, px])))

    def limb(self, points: list[tuple[float, float]], width: float, ramp: str, tone=3, outline: int | None = 0, end_width: float | None = None) -> None:
        """Ręka, noga, ogon albo kij: łamana o zmiennej grubości, jaśniejsza od strony światła (z lewej)."""
        end_width = width if end_width is None else end_width
        ys, xs = np.mgrid[0:self.h, 0:self.w] + 0.5
        best = np.full((self.h, self.w), np.inf)
        side = np.zeros((self.h, self.w))
        count = len(points) - 1
        for i, (a, b) in enumerate(zip(points[:-1], points[1:])):
            ax, ay, bx, by = a[0] + self.pivot[0] + 0.5, a[1] + self.pivot[1] + 0.5, b[0] + self.pivot[0] + 0.5, b[1] + self.pivot[1] + 0.5
            length = (bx - ax) ** 2 + (by - ay) ** 2 + 1e-6
            t = np.clip(((xs - ax) * (bx - ax) + (ys - ay) * (by - ay)) / length, 0, 1)
            dx, dy = xs - (ax + t * (bx - ax)), ys - (ay + t * (by - ay))
            radius = (width + (end_width - width) * (i + t) / count) / 2
            gap = np.hypot(dx, dy) - radius
            closer = gap < best
            best = np.where(closer, gap, best)
            side = np.where(closer, dx * 0.8 + dy * 0.6, side)
        mask = best <= 0.02
        tones = np.full(mask.shape, tone)
        tones[side <= -0.7] += 1
        tones[side >= 0.7] -= 1
        self._paint(mask, ramp, np.maximum(tones, 1), outline)

    def polygon(self, points: list[tuple[float, float]], ramp: str, tone=2, outline: int | None = 0, shade=None) -> np.ndarray:
        """Płaska plama; [shade] to funkcja (x, y) -> przesunięcie tonu."""
        shifted = [(x + self.pivot[0], y + self.pivot[1]) for x, y in points]
        mask = self._mask(lambda draw: draw.polygon(shifted, fill=1))
        tones = np.full(mask.shape, tone)
        if shade:
            for py, px in np.argwhere(mask):
                tones[py, px] = max(1, tone + shade(px - self.pivot[0], py - self.pivot[1]))
        self._paint(mask, ramp, tones, outline)
        return mask

    def line(self, points: list[tuple[float, float]], ramp: str, tone: int) -> None:
        shifted = [(x + self.pivot[0], y + self.pivot[1]) for x, y in points]
        ImageDraw.Draw(self.image).line(shifted, fill=self.color(ramp, tone))

    def wing(self, root: tuple[float, float], wrist: tuple[float, float], tips: list[tuple[float, float]], ramp: str, bone: str, tone=2) -> None:
        """Nietoperze skrzydło: błona wycięta w łuki między palcami i kości na wierzchu."""
        outline = [root, wrist]
        for i, tip in enumerate(tips):
            outline.append(tip)
            after = tips[i + 1] if i + 1 < len(tips) else root
            # Zatoka między końcami palców cofa się w stronę nadgarstka.
            middle = ((tip[0] + after[0]) / 2, (tip[1] + after[1]) / 2)
            outline.append((middle[0] + (wrist[0] - middle[0]) * 0.28, middle[1] + (wrist[1] - middle[1]) * 0.28))
        self.polygon(outline, ramp, tone, shade=lambda x, y: -1 if (x + y) % 5 == 0 else 0)
        for tip in tips:
            self.line([wrist, tip], bone, 1)
        self.limb([root, wrist], 1.6, bone, 2)
        self.dots([(wrist[0], wrist[1] - 2), (wrist[0], wrist[1] - 3)], bone, 3)
