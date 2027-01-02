"""Majordomus: wirująca masa czarnej energii, z której sterczą dziesiątki rąk, a w głębi świecą oczy.

Nie ma sylwetki człowieka. Rysunek jest ponad dwa razy większy od zwykłego Sługusa,
więc ma własną klatkę, ale tę samą siatkę pikseli i te same pozy co reszta.
"""

import math

import numpy as np

from succubi_art import Succubus as Posed
from succubi_art import ramps

CENTER = (0, -47)
TAU = math.tau

# Ręce: kąt wyjścia z masy, długość, wygięcie, rozmiar dłoni i to, czy są przed masą.
ARMS = [
    (-2.75, 30, -0.5, 1.0, False), (-2.25, 31, 0.5, 1.1, False), (-1.75, 27, -0.45, 1.0, False), (-1.3, 28, 0.5, 1.1, False), (-0.8, 31, -0.4, 1.0, False),
    (-0.3, 33, 0.45, 1.1, False), (0.3, 32, -0.5, 1.0, False), (2.75, 32, 0.5, 1.1, False), (3.3, 34, -0.35, 1.0, False),
    (-2.45, 20, 0.7, 1.25, True), (-0.55, 22, -0.7, 1.3, True), (0.55, 25, 0.55, 1.35, True), (2.5, 24, -0.6, 1.3, True), (-1.5, 17, 0.6, 1.15, True),
]
# Oczy w głębi: położenie względem środka, promień i kierunek spojrzenia.
EYES = [(6, -5, 6.0), (-10, -9, 3.6), (-4, 7, 3.0), (14, 8, 3.2), (17, -11, 2.4), (-16, 3, 2.2), (2, -18, 2.4), (5, 17, 2.0), (-10, 15, 1.8)]


class VoidPalette:
    RAMPS = {
        "void": "06030c 0e0818 1a0f2c 2a1846 40246c 6236a0 9058d8 c896ff",
        "arm": "06030c 100a1c 1c122e 2e1c4a 4a2e78 7c50bc",
        "eye": "30083c 8c1c9c f040e0 ffa0ff fff0ff",
    }


class Majordomus(Posed):
    palette = ramps(VoidPalette)
    size = (224, 124)
    pivot = (112, 116)
    scene_resources = """
[sub_resource type="Gradient" id="void"]
offsets = PackedFloat32Array(0, 0.25, 0.7, 1)
colors = PackedColorArray(0.72, 0.45, 1, 0, 0.56, 0.3, 0.92, 1, 0.12, 0.05, 0.22, 0.95, 0.02, 0.01, 0.05, 0)

[sub_resource type="Curve" id="shrink"]
_data = [Vector2(0, 0.5), 0.0, 0.0, 0, 0, Vector2(0.3, 1), 0.0, 0.0, 0, 0, Vector2(1, 0), 0.0, 0.0, 0, 0]
point_count = 3
"""
    # Cząsteczki są w pikselach rysunku, bo cała scena jest już powiększona.
    scene_nodes = """
[node name="Particles" type="CPUParticles2D" parent="."]
position = Vector2(0, -44)
amount = 64
lifetime = 1.6
preprocess = 1.6
local_coords = true
emission_shape = 2
emission_sphere_radius = 50.0
direction = Vector2(0, -1)
spread = 180.0
gravity = Vector2(0, -16)
initial_velocity_min = 6.0
initial_velocity_max = 18.0
orbit_velocity_min = 0.06
orbit_velocity_max = 0.16
scale_amount_min = 2.0
scale_amount_max = 4.0
scale_amount_curve = SubResource("shrink")
color_ramp = SubResource("void")
"""

    def __init__(self, pose):
        self.phase = {"rest": 0.0, "breathe": 0.5, "windup": 0.2, "strike": 0.6, "recover": 0.9}.get(pose.name)
        if self.phase is None:
            self.phase = {(5, 0): 0.0, (1, 0): 0.25, (-5, -1): 0.5, (0, -3): 0.75}[pose.near]
        super().__init__(pose)

    def draw(self):
        strike, windup = self.pose.name == "strike", self.pose.name == "windup"
        self.cx = CENTER[0] + {"windup": -5, "strike": 9, "recover": 3}.get(self.pose.name, 0)
        self.cy = CENTER[1] + {"breathe": 1, "windup": -2}.get(self.pose.name, 0) - (1 if self.pose.name == "pass" else 0)
        self.stretch = 1.16 if strike else 0.94 if windup else 1.0
        self.roots()
        for i, arm in enumerate(ARMS):
            if not arm[4]:
                self.reach(i, arm)
        self.mass()
        for eye in EYES:
            self.eye(*eye)
        for i, arm in enumerate(ARMS):
            if arm[4]:
                self.reach(i, arm)
        if strike:
            self.slashes()

    def radius(self, angle):
        """Postrzępiony brzeg masy; faluje z fazą, a w ciosie ciągnie się w stronę wroga."""
        turn = self.phase * TAU
        base = 30 + 2.6 * np.sin(3 * angle + turn) + 1.8 * np.sin(5 * angle - turn) + 1.4 * np.sin(8 * angle + turn)
        return base * (1 + (self.stretch - 1) * np.cos(angle))

    def roots(self):
        """Smugi, którymi masa dotyka ziemi: bez nich wisiałaby w powietrzu."""
        for i, (x, width) in enumerate([(-24, 5), (-13, 7), (0, 9), (12, 7), (23, 5)]):
            sway = 2.5 * math.sin(self.phase * TAU + i * 1.7)
            bottom = -1 - (i % 2) * 2
            self.f.limb([(self.cx + x * 0.7, self.cy + 18), (x * 0.9 + sway, self.cy + 34), (x * 1.15 - sway * 0.6, bottom - 1)], width, "void", 2, end_width=1.6)
            self.f.line([(self.cx + x * 0.7 - 1, self.cy + 24), (x * 0.9 + sway - 1, self.cy + 34)], "void", 4)

    def mass(self):
        f = self.f
        ys, xs = np.mgrid[0:f.h, 0:f.w] + 0.5
        dx, dy = xs - f.pivot[0] - self.cx, ys - f.pivot[1] - self.cy
        angle, distance = np.arctan2(dy, dx), np.hypot(dx, dy)
        edge = self.radius(angle)
        mask = distance < edge
        depth = distance / edge
        # Ramiona wiru zwijają się do środka; jasność rośnie ku górze po lewej.
        swirl = np.sin(3 * angle - distance * 0.33 + self.phase * TAU) + 0.5 * np.sin(5 * angle + distance * 0.5 + self.phase * TAU)
        light = (-dx * 0.55 - dy * 0.83) / 27
        tones = np.round(2.3 + swirl * (0.6 + depth * 1.6) + light * 1.0 * depth)
        tones[depth < 0.34] = np.minimum(tones[depth < 0.34], 1)
        f._paint(mask, "void", np.clip(tones, 1, 6).astype(int), 0)
        # Strzępy, które wir odrywa od brzegu
        for arm in range(3):
            points = []
            for step in range(9):
                a = -0.9 + arm * TAU / 3 + step * 0.17 - self.phase * TAU / 3
                r = self.radius(a) - 3 + step * 1.5
                points.append((self.cx + math.cos(a) * r, self.cy + math.sin(a) * r))
            f.limb(points, 5.0, "void", 3, end_width=1.0)
        # Iskry na grzbietach wiru
        for i in range(16):
            a = i * 2.4 + self.phase * TAU / 3
            r = 9 + (i * 7) % 16
            f.put(self.cx + math.cos(a) * r, self.cy + math.sin(a) * r, "void", 7 if i % 3 == 0 else 6)

    def eye(self, x, y, size):
        x, y = self.cx + x * self.stretch, self.cy + y
        self.f.limb([(x - size * 0.45, y), (x + size * 0.45, y)], size * 1.5 + 1.6, "void", 1, None)
        self.f.limb([(x - size * 0.45, y + size * 0.12), (x + size * 0.45, y - size * 0.12)], size * 1.15, "eye", 2, 1)
        self.f.limb([(x, y), (x + 0.6, y)], size * 0.66, "eye", 3, None)
        if size > 2.1:
            self.f.line([(x + 0.8, y - size * 0.34), (x + 0.8, y + size * 0.34)], "eye", 0 if size > 2.5 else 4)
            self.f.put(x - size * 0.3, y - size * 0.25, "eye", 4)

    def reach(self, i, arm):
        angle, length, bend, scale, front = arm
        turn = self.phase * TAU + i * 1.9
        angle += 0.11 * math.sin(turn)
        length += 2.5 * math.cos(turn)
        target = (math.cos(angle) * (24 + length), math.sin(angle) * (24 + length) * 0.86)
        if self.pose.name == "windup":
            # Wszystkie ręce cofają się i unoszą do ciosu.
            target = (target[0] * 0.62 - 22, target[1] * 0.8 - 13)
        elif self.pose.name == "strike":
            row = i / (len(ARMS) - 1) - 0.5
            target = (46 + 24 * math.cos(row * 2.6) + (i % 3) * 6, row * 92) if i not in (0, 8, 7) else (target[0] * 0.75, target[1] * 0.75)
        elif self.pose.name == "recover":
            target = (target[0] * 0.7 + 21, target[1] * 0.85 + 2)
        start = (self.cx + math.cos(angle) * (17 if front else 20), self.cy + math.sin(angle) * (17 if front else 20))
        if self.pose.name == "strike" and i not in (0, 8, 7):
            start = (self.cx + 19 - abs(row) * 14, self.cy + row * 42)
        end = (self.cx + target[0], min(self.cy + target[1], -11))
        mx, my = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
        dx, dy = end[0] - start[0], end[1] - start[1]
        elbow = (mx - dy * bend, my + dx * bend)
        if self.pose.name == "strike":
            elbow = (mx, my + (7 if i % 2 else -7))
        tone = 3 if front else 2
        width = 4.6 * scale if front else 4.0 * scale
        # Gięta ręka bez łokcia: łuk przez punkt zgięcia.
        curve = [tuple(start[k] * (1 - t) ** 2 + elbow[k] * 2 * t * (1 - t) + end[k] * t * t for k in (0, 1)) for t in np.linspace(0, 1, 9)]
        self.f.limb(curve, width, "arm", tone, end_width=width * 0.62)
        self.hand(end, math.atan2(end[1] - elbow[1], end[0] - elbow[0]), scale * 1.15, tone + 1, self.pose.name == "strike")

    def hand(self, at, angle, scale, tone, grabbing):
        """Dłoń z czterema długimi palcami i kciukiem."""
        x, y = at
        spread = 0.24 if grabbing else 0.36
        for finger in range(-2, 2):
            a = angle + (finger + 0.5) * spread * 1.6
            knuckle = (x + math.cos(a) * 4.2 * scale, y + math.sin(a) * 4.2 * scale)
            tip_angle = a + (0.5 if finger < 0 else -0.5) * (0.5 if grabbing else 0.9)
            tip = (knuckle[0] + math.cos(tip_angle) * 4.4 * scale, knuckle[1] + math.sin(tip_angle) * 4.4 * scale)
            self.f.limb([(x, y), knuckle, tip], 2.3 * scale, "arm", tone, end_width=1.0)
        thumb = angle + 1.5
        self.f.limb([(x, y), (x + math.cos(thumb) * 4.5 * scale, y + math.sin(thumb) * 4.5 * scale)], 2.2 * scale, "arm", tone, end_width=1.0)
        self.f.limb([(x, y), (x + math.cos(angle) * 1.5, y + math.sin(angle) * 1.5)], 4.6 * scale, "arm", tone, None)
        self.f.put(x - 1, y - 1, "arm", 5)

    def slashes(self):
        for radius, span, tone in ((84, 0.5, 6), (80, 0.36, 5)):
            points = [(self.cx + math.cos(a) * radius, self.cy + 2 + math.sin(a) * radius * 0.62) for a in np.linspace(-span, span, 12)]
            self.f.line(points, "void", tone)
