"""Majordomus: kłębiąca się masa czarnej energii o fioletowo-białych krawędziach, z rojem rąk i gronem świecących oczu.

Nie ma sylwetki człowieka. Jest ok. 2,4 raza wyższy od zwykłej jednostki, ale ma tę samą siatkę pikseli i te same pozy.
"""

import math

import numpy as np
from scipy import ndimage

from fighter import Fighter

CENTER = (0, -43)
RADIUS = 25
REACH = (49, 28, 37)  # zasięg dłoni w bok, w górę i w dół od środka masy

# Ręce w powietrzu: kąt (0 = w prawo, 90 = w dół), zasięg, grubość, wygięcie, warstwa (0 = z tyłu, 2 = przed masą).
ARMS = [
    (-172, 1.00, 3.4, 0.5, 0), (-154, 1.06, 3.2, -0.5, 0), (-136, 1.00, 3.4, 0.45, 0), (-118, 1.10, 3.2, -0.4, 0), (-102, 0.98, 3.2, 0.4, 0),
    (-84, 1.08, 3.4, -0.4, 0), (-66, 1.00, 3.2, 0.45, 0), (-48, 1.08, 3.4, -0.45, 0), (-30, 1.02, 3.2, 0.5, 0), (-12, 1.08, 3.4, -0.5, 0),
    (8, 1.00, 3.4, 0.5, 0), (26, 1.06, 3.2, -0.5, 0), (154, 1.08, 3.2, 0.5, 0), (172, 1.10, 3.4, -0.5, 0),
    (-150, 0.84, 4.4, -0.7, 2), (-98, 0.86, 4.0, 0.8, 2), (-34, 0.86, 4.6, 0.65, 2), (18, 0.84, 4.6, -0.7, 2), (160, 0.86, 4.6, 0.7, 2),
]
# Ręce oparte o ziemię: położenie dłoni, grubość, faza kroku i warstwa.
LEGS = [(-36, 3.6, 0.0, 0), (-9, 3.4, 0.55, 0), (16, 3.4, 0.2, 0), (38, 3.6, 0.7, 0), (-24, 4.8, 0.5, 2), (27, 4.8, 0.0, 2)]
# Oczy skupione w głębi: położenie, wzór i klatka bezczynności, w której mrugają.
EYES = [(-3, -3, "big", 9), (9, -6, "mid", 2), (7, 5, "mid", 9), (-12, -8, "mid", 1), (-10, 6, "low", 3), (16, 1, "low", 0), (1, -13, "low", 9), (-1, 9, "low", 2), (-17, 0, "dot", 2), (15, -12, "dot", 9), (-7, 14, "dot", 9), (-7, -15, "dot", 3)]
SHAPES = {
    "big": """
        ..mmmmm..
        .mpwwwpm.
        mpwwkwwpm
        mpwwkwwpm
        .mpwkwpm.
        ..mmmmm..
    """,
    "mid": """
        .mmmm.
        mpwkwm
        mpwkwm
        .mmmm.
    """,
    "low": """
        .mm.
        mwkm
        .mm.
    """,
    "dot": """
        pw
    """,
}
INK = {"m": ("eye", 1), "p": ("eye", 2), "w": ("eye", 4), "k": ("eye", 0)}


class Majordomus(Fighter):
    palette = {
        "void": "5626a8 07040f 0f081d 1a0f33 2c1958 5228a0 9458f0 d8baff ffffff",
        "arm": "5626a8 07040f 120a22 211340 3f2280 7c48dc c8a4ff",
        "back": "3c1c7c 07040f 0d0719 180e30 2c1a5a 5630a4 9468e0",
        "eye": "2a0648 a030f0 e48cff ffd8ff ffffff",
        "smear": "5626a8 9650f4 d4b0ff ffffff",
    }
    glow = ("smear",)
    size = (248, 134)
    pivot = (124, 122)
    shadow = (64, 15)
    hover = 3
    scene_resources = """
[sub_resource type="Gradient" id="void"]
interpolation_mode = 1
offsets = PackedFloat32Array(0, 0.15, 0.5, 0.85)
colors = PackedColorArray(0.85, 0.73, 1, 1, 0.58, 0.35, 0.94, 1, 0.34, 0.15, 0.66, 1, 0.1, 0.06, 0.2, 1)
"""
    # Iskry mają dokładnie jeden piksel rysunku, bo cała scena jest już powiększona.
    scene_nodes = """
[node name="Particles" type="CPUParticles2D" parent="."]
position = Vector2(0, -42)
amount = 36
lifetime = 1.5
preprocess = 1.5
local_coords = true
emission_shape = 2
emission_sphere_radius = 42.0
direction = Vector2(0, -1)
spread = 180.0
gravity = Vector2(0, -14)
initial_velocity_min = 4.0
initial_velocity_max = 14.0
orbit_velocity_min = 0.05
orbit_velocity_max = 0.14
color_ramp = SubResource("void")
"""

    def draw(self):
        p = self.pose
        # Przesunięcie masy, jej rozciągnięcie w poziomie i pionie.
        dx, dy, self.sx, self.sy = self.by_pose(
            {"idle": [(0, 0, 1, 1), (0, -1, 1.03, 1.03), (0, 0, 1.05, 1), (0, 1, 1.02, 0.97)][p.i % 4],
             "walk": [(4, 3, 1.14, 0.9), (1, -2, 0.96, 1.06), (4, 3, 1.14, 0.9), (1, -2, 0.96, 1.06)][p.i % 4]}.get(p.clip),
            windup=(-9, -2, 0.92, 1.06), strike=(13, 2, 1.22, 0.92), follow=(10, 2, 1.12, 0.95), recover=(3, 0, 1.02, 1),
        )
        self.cx, self.cy = CENTER[0] + dx, CENTER[1] + dy
        self.phase = p.turn + {"walk": 0.8, "attack": 1.6}.get(p.clip, 0)
        self.limbs(0)
        self.mass()
        self.eyes()
        self.limbs(2)
        if p.name in ("strike", "follow"):
            self.slashes()

    def limbs(self, layer):
        for k, leg in enumerate(LEGS):
            if leg[3] == layer:
                self.crawl(k, *leg)
        for k, arm in enumerate(ARMS):
            if arm[4] == layer:
                self.reach(k, *arm)

    # Masa

    def rim(self, a):
        """Promień masy pod kątem [a]: garby wędrują po brzegu z każdą klatką."""
        t = self.phase
        return RADIUS - 2.4 + 5.0 * abs(math.sin(4.5 * a + t / 2)) + 1.6 * math.sin(3 * a - t)

    def mass(self):
        s, t = self.s, self.phase
        # Strugi spływają z masy ku ziemi i zwężają się jak dym.
        for k, (x, low) in enumerate(((-19, -9), (-5, -4), (8, -7), (21, -10))):
            drip = 2.4 * math.sin(t + k * 1.9)
            s.tube([(self.cx + x * 0.8, self.cy + 14, 13), (self.cx + x * 0.95, self.cy + 24, 9), (x * 1.05 + drip, low - 7, 5), (x * 1.1 - drip, low, 1.4)], "void", (1, 2, 3, 6))
        # Jęzory energii odrywają się od brzegu i zawijają zgodnie z wirem.
        for k in range(7):
            a = k * math.tau / 7 + t / 7
            points = [(self.cx + math.cos(a + j * 0.2) * (self.rim(a) - 4 + j * j * 0.75) * self.sx, self.cy + math.sin(a + j * 0.2) * (self.rim(a) - 4 + j * j * 0.75) * self.sy, 7.5 - j * 1.6) for j in range(5)]
            s.tube(points, "void", (1, 2, 3, 6))
        ring = [(self.cx + math.cos(a) * self.rim(a) * self.sx, self.cy + math.sin(a) * self.rim(a) * self.sy) for a in np.linspace(0, math.tau, 72, endpoint=False)]
        mask = s.blob(ring, "void", 1)
        ys, xs = np.mgrid[0:s.h, 0:s.w] + 0.5
        dx, dy = (xs - s.pivot[0] - self.cx) / self.sx, (ys - s.pivot[1] - self.cy) / self.sy
        angle, distance = np.arctan2(dy, dx), np.hypot(dx, dy)
        depth = ndimage.distance_transform_edt(mask)
        light = (-dx * 0.55 - dy * 0.83) / RADIUS
        # Ramiona wiru: dwa czyste tony na czerni, przygaszone w środku, żeby oczy świeciły na ciemnym tle.
        swirl = np.sin(3 * angle + distance * 0.34 - t)
        level = np.where(swirl > 0.35, 3, np.where(swirl > -0.25, 2, 1))
        level = np.where((swirl > 0.8) & (distance > 13), 4, level)
        level = np.where(distance < 11, np.minimum(level, 2), level)
        # Brzeg: od fioletu po biel od strony światła.
        level = np.where(depth <= 3, np.maximum(level, np.where(light > 0.1, 5, 4)), level)
        level = np.where(depth <= 1.5, np.where(light > 0.55, 8, np.where(light > 0, 7, np.where(light > -0.6, 6, 5))), level)
        s.level[mask] = s._clean(level, mask)[mask]

    def eyes(self):
        p = self.pose
        look = self.by_pose({"walk": 1}.get(p.clip, (0, 1, 1, 0)[p.i % 4]), windup=-1, strike=2, follow=2)
        for x, y, shape, blink in EYES:
            art = [line.strip() for line in SHAPES[shape].strip().splitlines()]
            x, y = self.cx + x * self.sx + look - len(art[0]) / 2, self.cy + y * self.sy - len(art) / 2
            if p.clip == "idle" and p.i == blink:
                self.s.line([(x + 0.5, y + len(art) / 2), (x + len(art[0]) - 0.5, y + len(art) / 2)], "eye", 1)
            else:
                self.s.stamp(SHAPES[shape], x, y, INK)

    # Ręce

    def reach(self, k, degrees, far, width, bend, layer):
        """Ręka wijąca się w powietrzu; w ataku rój cofa się, a potem uderza wachlarzem w stronę wroga."""
        p, a = self.pose, math.radians(degrees)
        wave = math.sin(self.phase + k * 2.4)
        a += 0.13 * wave
        far += 0.06 * math.cos(self.phase + k * 1.7)
        up = REACH[1] if math.sin(a) < 0 else REACH[2]
        tip = (math.cos(a) * REACH[0] * far, math.sin(a) * up * far)
        hold = 0.88 if layer else 0.6
        root = (math.cos(a) * RADIUS * hold, math.sin(a) * RADIUS * hold)
        attackers = sorted((math.sin(math.radians(arm[0])), n) for n, arm in enumerate(ARMS) if math.cos(math.radians(arm[0])) > -0.85 or arm[4])
        rank = [n for _, n in attackers]
        attacks = k in rank
        if p.name == "windup":
            tip = (tip[0] * 0.66 - 14, tip[1] * 0.96 - 5)
            bend *= 1.5
        elif p.name in ("strike", "follow") and attacks:
            spread = (rank.index(k) / (len(rank) - 1) - 0.5) * (1.9 if p.name == "strike" else 2.1)  # miejsce w wachlarzu
            length = (66 if rank.index(k) % 2 else 54) * (1 if p.name == "strike" else 0.84)
            tip = (math.cos(spread) * length, math.sin(spread) * length * 0.72 + (0 if p.name == "strike" else 5))
            root = (math.cos(spread * 1.3) * RADIUS * hold, math.sin(spread * 1.3) * RADIUS * hold)
            bend *= 0.35 if p.name == "strike" else 0.7
        elif p.name == "strike":
            tip = (tip[0] * 0.8, tip[1] * 0.9)
        elif p.name == "recover":
            tip = (tip[0] * 0.88 + 7, tip[1] * 0.95)
        end = (self.cx + tip[0], min(self.cy + tip[1], -7))
        self.limb((self.cx + root[0], self.cy + root[1]), end, width, bend * (1 + 0.3 * wave), layer, claw=p.name == "strike")

    def crawl(self, k, x, width, offset, layer):
        """Ręka podpierająca masę: w marszu przekłada się jak odnóże, w bezczynności ugniata ziemię."""
        p = self.pose
        cycle = p.turn + offset * math.tau
        lift = 0.0
        if p.clip == "walk":
            x += math.cos(cycle) * 8 + 2
            lift = max(math.sin(cycle), 0) * 8
        elif p.clip == "idle":
            lift = max(math.sin(cycle), 0) * 1.6
        else:
            x += self.by_pose(0, windup=-3, strike=4, follow=4, recover=1)
        root = (self.cx + x * 0.6, self.cy + RADIUS * (0.95 - abs(x) / 90))
        out = 1 if x > self.cx * 0.3 else -1
        self.limb(root, (x, -5 - lift), width, -out * 0.24, layer, down=True)

    def limb(self, root, end, width, bend, layer, down=False, claw=False):
        """Miękkie ramię w kształcie S z dłonią o czterech palcach i kciuku."""
        s, ramp = self.s, "arm" if layer else "back"
        dx, dy = end[0] - root[0], end[1] - root[1]
        first = (root[0] + dx * 0.35 - dy * bend * 0.75, root[1] + dy * 0.35 + dx * bend * 0.75)
        second = (root[0] + dx * 0.75 - dy * bend * 0.3, root[1] + dy * 0.75 + dx * bend * 0.3)
        tones = (1, 2, 3, 5) if layer else (1, 1, 2, 4)
        s.tube([(*root, width + 1.2), (*first, width + 0.3), (*second, width - 0.6), (*end, width - 1.2)], ramp, tones)
        angle = math.radians(90) if down else math.atan2(end[1] - second[1], end[0] - second[0])
        size = 0.82 + width * 0.09
        spread = 0.36 if claw else 0.52
        fingers = [(-1.6, 6.2), (-0.5, 8.4), (0.5, 8.2), (1.6, 6.0)]
        if down:  # palce rozłożone płasko na ziemi
            spread, fingers = 0.8, [(-1.5, 7.6), (-0.6, 4.6), (0.6, 4.6), (1.5, 7.6)]
        shapes = []
        for turn, length in fingers:
            a = angle + turn * spread
            knuckle = (end[0] + math.cos(a) * length * 0.55 * size, end[1] + math.sin(a) * length * 0.55 * size)
            curl = a - math.copysign(0.1 if claw else 0.3, turn)
            shapes.append((knuckle, (knuckle[0] + math.cos(curl) * length * 0.5 * size, knuckle[1] + math.sin(curl) * length * 0.5 * size)))
        # Najpierw kontur całej dłoni, potem czysty środek, więc palce nie zamieniają się w kratkę.
        s.ball(*end, 2.0 * size, 1.9 * size, ramp, tones[1])
        for edge in (0, None):
            for knuckle, tip in shapes:
                s.tube([(*end, 1.8), (*knuckle, 1.5), (*tip, 1.0)], ramp, tones[1], smooth=False, edge=edge)
        s.ball(*end, 1.9 * size, 1.8 * size, ramp, tones[1:], edge=None)
        for _, tip in shapes:
            s.dots([tip], ramp, 6 if layer else 5)

    def slashes(self):
        """Fioletowo-białe smugi po ciosie roju."""
        s, strike = self.s, self.pose.name == "strike"
        for y, r, a, b in ((-64, 62, -34, 8), (-43, 74, -18, 14), (-24, 62, -8, 30)):
            s.arc(self.cx, y + 2, r, a, b, 7 if strike else 2.4, "smear", (0, 1, 2, 3) if strike else (0, 1), squash=0.8)
        for x, y in ((66, -88), (76, -68), (80, -44), (76, -20)):
            s.dots([(self.cx + x - (0 if strike else 4), y)], "smear", 2)
