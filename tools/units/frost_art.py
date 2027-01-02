"""Rysunki pięciu Lodowych na planszę: ta sama siatka, pivot i pozy co u Sukubów.

Kolory pochodzą z palet portretów w tools/cards, więc model i karta to ta sama postać.
"""

import math

from pixel_figure import grid
from succubi_art import PIVOT, Pose, ramps
from succubi_art import Succubus as Humanoid

import portrait_elemental, portrait_goblin_eskimo, portrait_king, portrait_witch, portrait_wolf  # noqa: E402

LIGHT = (-0.55, -0.83)


class Frost(Humanoid):
    def gem(self, points, ramp="ice", tone=3, spread=2, center=None):
        """Bryła lodu: ścianki zbiegają się w środku, jaśniejsze od strony światła."""
        cx, cy = center or (sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points))
        self.f.polygon(points, ramp, tone)
        for i, (ax, ay) in enumerate(points):
            bx, by = points[(i + 1) % len(points)]
            dx, dy = (ax + bx) / 2 - cx, (ay + by) / 2 - cy
            lit = (dx * LIGHT[0] + dy * LIGHT[1]) / (math.hypot(dx, dy) + 1e-6)
            inner = [(cx, cy), (ax + (cx - ax) * 0.08, ay + (cy - ay) * 0.08), (bx + (cx - bx) * 0.08, by + (cy - by) * 0.08)]
            self.f.polygon(inner, ramp, max(1, round(tone + spread * lit)), outline=None)

    def at(self, points):
        """Przesuwa punkty razem z tułowiem."""
        return [(x + self.dx, y + self.dy) for x, y in points]


class Elemental(Frost):
    """Kolos z brył lodu: ogromne barki ze śniegiem, pięści jak głazy i rycząca paszcza."""

    palette = ramps(portrait_elemental)
    HEAD = """
        ......K..K......
        .....K6KK5K.K...
        ..K.K655K54KK...
        .K6KK654454K5K..
        .K65K5544434K4K.
        .K54455443433K..
        .KKKK544KKKK3K..
        .K4kEKK4KEEk3K..
        .K54EEK5KEk43K..
        .K5444555443K...
        .KtvtvttvtvtK...
        .K5vvvvvvvv4K...
        .K4vvvvvvvv3K...
        .K5tvtvtvvt4K...
        ..K55454554K....
        ...K4K5K44K.....
        ....K.K6K.......
        .......K........
    """
    INK = {"K": ("ice", 0), "k": ("void", 0), "v": ("void", 0), "t": ("tooth", 4), "E": ("eye", 3)} | {str(i): ("ice", i) for i in range(1, 7)}

    def fist(self, at, tone=3, big=1.0):
        x, y = at
        r = 5.5 * big
        self.gem([(x - r, y - 1), (x - r * 0.5, y - r), (x + r * 0.6, y - r), (x + r, y - 1), (x + r * 0.7, y + r * 0.8), (x - r * 0.6, y + r * 0.8)], "ice", tone)
        self.f.line([(x - r * 0.1, y - r * 0.4), (x + r * 0.9, y - r * 0.4)], "ice", 1)
        self.f.line([(x - r * 0.1, y + r * 0.25), (x + r * 0.8, y + r * 0.25)], "ice", 1)

    def block_leg(self, foot, hip, tone):
        x, y = foot
        self.f.limb([(hip + self.pose.lean * 0.4, -15 + self.dy), ((hip + x) / 2 + 1, -8 + y * 0.6)], 7.5, "deep", tone)
        self.gem([(x - 5, y - 1), (x - 4, y - 8), (x + 1, y - 10), (x + 5, y - 7), (x + 7, y - 1)], "ice", tone)

    def draw(self):
        p, swing = self.pose, self.pose.swing
        near_hand, far_hand = {
            "windup": ((-13, -44), (15, -17)),
            "strike": ((19, -17), (9, -12)),
            "recover": ((10, -14), (14, -15)),
        }.get(p.name, ((-15 - swing * 0.8, -12), (17 + swing * 0.6, -14)))
        far = (far_hand[0] + self.dx, far_hand[1] + self.dy)
        near = (near_hand[0] + self.dx, near_hand[1] + self.dy)
        # Dalsza ręka i kryształ na plecach
        self.gem(self.at([(-10, -34), (-13, -48), (-7, -45), (-2, -36)]), "ice", 4)
        self.f.limb([*self.at([(11, -30)]), ((11 + self.dx + far[0]) / 2 + 2, (-30 + self.dy + far[1]) / 2), far], 6.5, "deep", 2)
        self.gem(self.at([(6, -38), (12, -40), (18, -35), (17, -28), (9, -27)]), "ice", 2)
        self.fist(far, 2, 0.95)
        far_foot, near_foot = (p.far[0] + 3, p.far[1]), (p.near[0] - 3, p.near[1])
        self.block_leg(far_foot, 4, 2)
        self.block_leg(near_foot, -4, 3)
        # Tułów: dwie płyty piersi i zwężający się brzuch
        self.gem(self.at([(-7, -24), (6, -24), (6, -14), (2, -12), (-4, -12), (-7, -15)]), "deep", 3)
        self.f.line(self.at([(-6, -19), (5, -19)]), "deep", 0)
        self.f.line(self.at([(0, -23), (-0.5, -13)]), "deep", 0)
        self.gem(self.at([(-11, -35), (-1, -35), (-1, -22), (-8, -22), (-12, -28)]), "ice", 3)
        self.gem(self.at([(0, -35), (11, -34), (11, -27), (7, -22), (0, -22)]), "ice", 3)
        head_shift = {"strike": 2, "windup": -1}.get(p.name, 0)
        self.f.stamp(grid(self.HEAD), -4 + self.dx + head_shift, -45 + self.dy, self.INK)
        # Bliższe ramię na wierzchu
        raised = p.name == "windup"
        shoulder = (-13 + self.dx, -31 + self.dy)
        elbow = (-19 + self.dx, -37 + self.dy) if raised else ((shoulder[0] + near[0]) / 2 - 2, (shoulder[1] + near[1]) / 2 + 1)
        self.f.limb([shoulder, elbow, near], 7.0, "deep", 3)
        self.gem(self.at([(-20, -33), (-17, -39), (-9, -41), (-4, -36), (-6, -28), (-14, -25)]), "ice", 3)
        self.f.polygon(self.at([(-19, -35), (-16, -40), (-9, -42), (-5, -37), (-9, -38), (-12, -35), (-15, -37)]), "snow", 4, outline=1)
        self.f.dots([(round(x), round(y)) for x, y in self.at([(-17, -32), (-17, -31), (-10, -34), (-10, -33), (-10, -32)])], "ice", 6)
        self.fist(near, 3, 1.15 if p.name == "strike" else 1.05)
        if p.name == "strike":
            x, y = near
            for a, b in (((9, -5), (13, -8)), ((10, 0), (15, 0)), ((9, 5), (12, 8))):
                self.f.line([(x + a[0], y + a[1]), (x + b[0], y + b[1])], "ice", 6)


class Wolf(Frost):
    """Basior na czterech łapach: kłus po przekątnych, kolce lodu na grzbiecie, skok z kłapnięciem."""

    palette = ramps(portrait_wolf)
    HEAD = """
        ....KK.......KK...
        ...KWwK.....KwK...
        ...KWdWK...KWdK...
        ...KWdWWKKKWWdK...
        ..KWWWWWWsWWWwK...
        .KWWWwWWWsWWWWK...
        KwWWwWkkWsWkkWK...
        .KwWWWWkEbWWEbkK..
        KwwWWwWWWWWWWWWWK.
        .KwwWWwWWwWWWWWnnn
        KwwwWWwWWkkkWWWWnn
        .KKwwWWwWWtktktkk.
        ...KwwwWWwwWWWK...
        ....KKwwwKKKKK....
        ......KKK.........
    """
    BITE = """
        ....KK.......KK...
        ...KWwK.....KwK...
        ...KWdWK...KWdK...
        ...KWdWWKKKWWdK...
        ..KWWWWWWsWWWwK...
        .KWWWwWWWsWWWWKK..
        KwWWwWkkWsWkkWWWK.
        .KwWWWWkEbWWEbkWnn
        KwwWWwWWWWWWWWWWnn
        .KwwWWwWkkWWWWWWK.
        KwwwWWwkrtkktkktk.
        .KKwwWwkrrrkkkkk..
        ...KwwwkrrrrtktK..
        ....KKwwkkWWWWK...
        ......KKKKKKKK....
    """
    INK = {
        "K": ("fur", 0), "w": ("fur", 4), "W": ("fur", 6), "s": ("fur", 3), "d": ("fur", 1), "k": ("dark", 0), "n": ("dark", 1),
        "E": ("eye", 1), "b": ("eye", 3), "t": ("tooth", 3), "r": ("mouth", 2),
    }

    def paw(self, hip, foot, tone, hind):
        x, y = foot
        hx, hy = hip
        # Tylna łapa łamie się w skoku, przednia jest prawie prosta.
        knee = ((hx + x) / 2 + (-3 if hind else 1.5), (hy + y) / 2 + (1 if hind else 0))
        self.f.limb([(hx, hy), knee, (x, y - 2)], 6.0 if hind else 5.0, "fur", tone, end_width=3.0)
        self.f.limb([(x, y - 1.6), (x + 2.6, y - 1.6)], 2.6, "fur", tone + 1)
        self.f.dots([(round(x + 4), round(y - 1))], "ice", 4)

    def draw(self):
        p, x, y = self.pose, self.dx, self.dy
        leap = p.name == "strike"
        if leap:
            feet = {"near_front": (17, -7), "far_front": (20, -10), "near_hind": (-17, 0), "far_hind": (-13, 0)}
            y -= 2
        elif p.name == "windup":
            feet = {"near_front": (6, 0), "far_front": (11, 0), "near_hind": (-15, 0), "far_hind": (-10, 0)}
            y += 2
        else:
            # Po przekątnej: bliższa przednia idzie razem z dalszą tylną.
            a, b = p.near, p.far
            resting = p.name in ("rest", "breathe")
            a, b = ((0, 0), (0, 0)) if resting else (a, b)
            feet = {"near_front": (8 + a[0], a[1]), "far_front": (12 + b[0], b[1]), "near_hind": (-14 + b[0], b[1]), "far_hind": (-9 + a[0], a[1])}
        hips, chest = (-11 + x * 0.5, -14 + y), (8 + x, -14 + y)
        sway = p.flap * 2
        self.f.limb([(hips[0] - 4, hips[1] - 4), (-20 + x * 0.5, -17 + y - sway), (-27 + x * 0.5, -14 + y - sway * 1.5)], 5.5, "fur", 4, end_width=2.0)
        self.paw((hips[0] + 3, hips[1]), feet["far_hind"], 2, True)
        self.paw((chest[0] + 3, chest[1]), feet["far_front"], 2, False)
        # Kadłub: zad, brzuch i głęboka klatka z grzywą
        ragged = lambda px, py: 1 if py < -19 + y else -2 if py > -12 + y + (px % 3) * 0.7 else -1 if py > -15 + y + (px % 4) * 0.7 else 0
        self.f.polygon([(-17 + x * 0.5, -18 + y), (-12 + x * 0.5, -22 + y), (0 + x, -22 + y), (10 + x, -26 + y), (16 + x, -20 + y), (14 + x, -9 + y), (9 + x, -7 + y),
                        (6 + x, -9 + y), (0 + x, -10 + y), (-8 + x * 0.5, -11 + y), (-14 + x * 0.5, -9 + y), (-17 + x * 0.5, -13 + y)], "fur", 4, shade=ragged)
        for sx, sy, h, lean in [(-9, -21, 6, -3), (-3, -22, 8, -4), (4, -24, 10, -5)]:
            self.gem([(sx - 2 + x, sy + 1 + y), (sx + lean + x, sy - h + y), (sx + 3 + x, sy + y)], "ice", 4, 1)
        # Nieregularne kosmyki zamiast wzoru na boku
        for tx, ty in ((-8, -17), (-4, -19), (-2, -15), (1, -18), (4, -14)):
            self.f.line([(tx + x, ty + y), (tx - 2 + x, ty + 1 + y)], "fur", 2)
        self.paw(hips, feet["near_hind"], 4, True)
        self.paw(chest, feet["near_front"], 4, False)
        # Grzywa: postrzępiony kołnierz za głową
        self.f.polygon([(8 + x, -27 + y), (4 + x, -25 + y), (5 + x, -22 + y), (2 + x, -20 + y), (5 + x, -18 + y), (3 + x, -15 + y), (7 + x, -15 + y), (7 + x, -11 + y), (11 + x, -13 + y),
                        (14 + x, -10 + y), (16 + x, -15 + y), (17 + x, -22 + y)], "fur", 5, shade=lambda px, py: -2 if px < 5 + x or py > -14 + y else 0)
        for tx, ty in ((7, -21), (8, -17), (12, -16)):
            self.f.line([(tx + x, ty + y), (tx - 2 + x, ty + 2 + y)], "fur", 3)
        self.f.line([(14 + x, -9 + y), (14 + x, -7 + y)], "ice", 4)
        head_y = {"windup": -27, "strike": -33}.get(p.name, -33)
        self.f.stamp(grid(self.BITE if p.name in ("strike", "windup") else self.HEAD), 6 + round(x) + (2 if leap else 0), head_y + round(y), self.INK)
        if leap:
            self.f.line([(28, -35), (32, -31), (33, -25)], "ice", 5)
            self.f.line([(27, -12), (31, -15), (33, -20)], "ice", 5)


class Goblin(Frost):
    """Konstruktor w futrze: piecyk na plecach i dysza, z której strzela ogniem."""

    palette = ramps(portrait_goblin_eskimo, skin="0e2410 1e4418 346822 52902c 7ab43c a6d05a")
    HEAD = """
        ......cccccc.......
        ....ccCDDDCCcc.....
        ...cCfFFFfFFfCc....
        ..cDfFWFFWFFFfCc...
        ..cCFWbbbbbbbFfc...
        .cDfFbYYbbYYbbFc..g
        .cDfbYwGYYwGYbFfcgH
        .cCfbYGGYYGGYbFfgHg
        .cCfFbYYbbYYbgFgHg.
        .cBfFggggggggggFg..
        .cBfFkkkHhkkkgFfc..
        .cBffgAkHhAkggFfc..
        ..cBfghgHHhhhgFc...
        ..cBffgtttttgFfc...
        ...cBffgtttgFfc....
        ....ccfFggFFfc.....
        ......cffffcc......
    """
    BODY = """
        ...cDLCfFCLCc...
        ..cDCLCFfCLCBc..
        .cDCCLCfFCLCCBc.
        .cDCCLCFfCLCCBc.
        .cDCCCCfFCCCCBc.
        .clLLLLYYLLLLlc.
        .cDCPPCFfCCPPBc.
        .cDCPPCfFCCPPBc.
        .cfFfFfFfFfFfFc.
        ..cccccccccccc..
    """
    INK = {
        "c": ("coat", 0), "B": ("coat", 2), "C": ("coat", 4), "D": ("coat", 5), "f": ("fur", 3), "F": ("fur", 4), "W": ("fur", 5), "b": ("leather", 1),
        "Y": ("brass", 4), "G": ("glass", 2), "w": ("glass", 4), "g": ("goblin", 2), "h": ("goblin", 4), "H": ("nose", 3), "k": ("eye", 0), "A": ("eye", 2),
        "t": ("tooth", 3), "l": ("leather", 0), "L": ("leather", 3), "P": ("patch", 2),
    }

    def stove(self):
        x, y, beat = self.dx, self.dy, 1 if self.pose.name in ("breathe", "pass", "strike") else 0
        self.f.polygon(self.at([(-15, -27), (-7, -27), (-7, -10), (-15, -10)]), "iron", 3, shade=lambda px, py: 1 if px < -12 + x else 0)
        self.f.polygon(self.at([(-16, -28), (-14, -31), (-8, -31), (-6, -28)]), "brass", 3)
        for row in (-24, -20, -16):
            self.f.line(self.at([(-16, row), (-10, row + 1)]), "hot", 4)
            self.f.line(self.at([(-16, row + 1), (-10, row + 2)]), "hot", 2)
        self.f.limb(self.at([(-11, -32), (-11, -36)]), 2.4, "iron", 3)
        self.f.polygon(self.at([(-13, -37), (-9, -37), (-9, -36), (-13, -36)]), "brass", 4)
        big = 9 if self.pose.name == "windup" else 5 + beat
        side = 1 if beat else -1
        for scale, tone in ((1.0, 2), (0.65, 3), (0.35, 5)):
            h, w = big * scale, big * 0.42 * scale
            shape = [(-1, -0.1), (-0.8, -0.6), (-0.3, -0.45), (0.1, -1), (0.5, -0.55), (1, -0.4), (0.8, 0)]
            self.f.polygon([(-11 + x + side * px * w, -38 + y + py * h) for px, py in shape], "flame", tone, outline=0 if scale == 1 else None)

    def nozzle(self, at, angle):
        """Dysza z mosiądzu na wężu od piecyka."""
        x, y = at
        c, s = math.cos(angle), math.sin(angle)
        self.f.limb([*self.at([(-9, -11)]), (x - 5, y + 6), (x - c * 2, y - s * 2)], 1.6, "hot", 2)
        self.f.limb([(x - c * 2, y - s * 2), (x + c * 6, y + s * 6)], 2.6, "brass", 3)
        self.f.limb([(x + c * 7, y + s * 7), (x + c * 8.5, y + s * 8.5)], 3.8, "brass", 4)

    def draw(self):
        p, swing = self.pose, self.pose.swing
        near_hand, far_hand, angle = {
            "windup": ((-2, -13), (4, -15), -0.9),
            "strike": ((9, -16), (13, -17), -0.05),
            "recover": ((6, -14), (9, -15), -0.35),
        }.get(p.name, ((4 - swing * 0.3, -12), (8 + swing * 0.2, -14), -0.6))
        self.stove()
        self.arm((6, -18), far_hand, "coat", "coat", 3.4, tone=3, palm=False)
        self.legs("coat", "leather", width=3.8, boot_height=4)
        self.body(self.BODY, self.INK, -7, -20)
        grip = (near_hand[0] + self.dx, near_hand[1] + self.dy)
        self.nozzle(grip, angle)
        self.head(self.HEAD, self.INK, -9, -36)
        self.f.limb(self.at([(far_hand[0], far_hand[1]), (far_hand[0] + 0.5, far_hand[1])]), 3.4, "patch", 2)
        self.arm((-5, -18), near_hand, "coat", "coat", 4.0, tone=4, palm=False)
        self.f.limb([(grip[0] - 2, grip[1] + 0.5), (grip[0] - 2, grip[1] + 0.5)], 4.2, "fur", 4)
        self.f.limb([grip, grip], 4.0, "patch", 3)
        if p.name == "strike":
            x, y = grip[0] + 9, grip[1]
            for scale, tone in ((1.0, 2), (0.66, 3), (0.34, 5)):
                self.f.polygon([(x + px * scale, y + py * scale) for px, py in ((0, -2), (5, -5), (6, -2), (11, -3), (8, 0), (12, 2), (6, 2), (4, 5), (0, 2))], "flame", tone, outline=0 if scale == 1 else None)
            self.f.dots([(round(x) + 9, round(y) - 7), (round(x) + 11, round(y) + 6), (round(x) + 4, round(y) - 8)], "flame", 3)


class Witch(Frost):
    """Zgarbiona starucha: kapelusz z zagiętym czubkiem, haczykowaty nos i kostur z kryształem."""

    palette = ramps(portrait_witch)
    hip = -12
    shoulder = -19
    HEAD = """
        .......kkkkk.........
        .....kkhHHhhkk.......
        ....kHShhhkkkhk......
        ...kHSShhk...khk.....
        ...kHShhhk....kIk....
        ..kSSHhhhhk....I.....
        ..kbBBBBBbbk.........
        ..kbbBBBbbbbk........
        .kSSSHHHHHhhhkkk.....
        kSSHHHHhhhhhhhhhkkk..
        kkIkkkkkkkkkkkkkkkkkk
        ..IqWwqxssfffffxkkI..
        ..qWwWqsWWsfWWWq.I...
        ..qWwwqskesskeFx.....
        .qwWWqxssffsfFffx....
        .qWwWqxsfxsssxFFfx...
        .qWwwqqsfxxssfxxfFx..
        .qwWwq.xssffffx.xfx..
        .qWwwq.xsxxxxx...x...
        .qwWq...xsffFfx......
        .qwwq....xxxxx.......
        ..qWwq...............
        ..qwq................
        ...q.................
    """
    INK = {
        "k": ("hat", 0), "h": ("hat", 3), "H": ("hat", 4), "S": ("snow", 4), "b": ("band", 2), "B": ("band", 3), "I": ("ice", 4),
        "q": ("hair", 1), "w": ("hair", 3), "W": ("hair", 5), "x": ("skin", 1), "s": ("skin", 3), "f": ("skin", 4), "F": ("skin", 5), "e": ("eye", 3),
    }

    def staff(self, grip, lean):
        """Kostur; [lean] to wychylenie czubka względem uchwytu."""
        x, y = grip
        top = (x + lean * 0.62, y - 19)
        self.f.limb([(x - lean * 0.45, -1), (x, y), top], 2.2, "wood", 3)
        for side in (-1, 1):
            self.f.limb([top, (top[0] + side * 3.2, top[1] - 3), (top[0] + side * 2.8, top[1] - 6)], 1.3, "wood", 3)
        self.gem([(top[0] - 2.6, top[1] - 6), (top[0], top[1] - 12), (top[0] + 2.8, top[1] - 6), (top[0], top[1])], "ice", 4, 1)
        return top[0], top[1] - 6

    def draw(self):
        p, x, y, swing = self.pose, self.dx, self.dy, self.pose.swing
        front, back = max(p.near[0], p.far[0]) * 0.5, min(p.near[0], p.far[0]) * 0.5
        near_hand, far_hand, lean = {
            "windup": ((8, -17), (11, -21), -7),
            "strike": ((14, -15), (17, -18), 8),
            "recover": ((12, -15), (14, -19), 3),
        }.get(p.name, ((11 - swing * 0.2, -14), (13 - swing * 0.2, -18), 0))
        for foot, tone in ((p.far, 2), (p.near, 3)):
            self.f.limb([(foot[0], foot[1] - 1.6), (foot[0] + 2.8, foot[1] - 1.6)], 2.2, "band", tone)
        # Garb: plecy są wyżej niż kark, a szata wlecze się z tyłu
        sway = {"step": 2, "strike": 3}.get(p.name, 0) + p.flap
        self.f.polygon([(-13 + x, -24 + y), (-8 + x, -29 + y), (0 + x, -28 + y), (6 + x, -21 + y), (6 + x, -13 + y), (7 + front, -2), (4 + front * 0.5, -3), (1, -1), (-3, -3), (-7 + back, -1),
                        (-10 + back - sway, -3), (-14 + back - sway, -1), (-14 + x, -14 + y)], "robe", 3,
                       shade=lambda px, py: 1 if px < -9 and py < -12 else -1 if (px * 3 + py) % 11 < 2 or px > 4 else 0)
        for px, py in ((-9, -12), (-4, -9), (-10, -7)):
            self.f.line([(px + x, py + y), (px - 1 + x, py + 4 + y)], "robe", 1)
        # Postrzępione futro na garbie i sople
        self.f.polygon([(-14 + x, -22 + y), (-13 + x, -27 + y), (-8 + x, -31 + y), (0 + x, -29 + y), (3 + x, -23 + y), (0 + x, -24 + y), (-1 + x, -20 + y), (-4 + x, -23 + y), (-6 + x, -18 + y), (-9 + x, -22 + y),
                        (-12 + x, -17 + y)], "fur", 3, shade=lambda px, py: 1 if py < -27 + y else -1 if px > -1 + x or py > -21 + y else 0)
        for tx, ty in ((-11, -24), (-8, -27), (-6, -22), (-3, -26), (-12, -20), (0, -25)):
            self.f.line(self.at([(tx, ty), (tx - 1, ty + 3)]), "fur", 1)
            self.f.line(self.at([(tx + 1, ty), (tx, ty + 2)]), "fur", 4)
        self.f.line(self.at([(-11, -29), (-6, -31)]), "snow", 4)
        for px, py, length in ((-12, -16, 4), (-6, -17, 3)):
            self.f.line(self.at([(px, py), (px, py + length)]), "ice", 4)
        grip = (far_hand[0] + x, far_hand[1] + y)
        self.arm((4, self.shoulder - 1), far_hand, "robe", "skin", 2.4, tone=2)
        crystal = self.staff(grip, lean)
        self.f.limb([grip, grip], 2.4, "skin", 4)
        extra = {"strike": 1, "windup": -1}.get(p.name, 0)
        self.f.stamp(grid(self.HEAD), -6 + x + extra, -41 + y, self.INK)
        # Bliższa ręka w szerokim rękawie
        hand = self.arm((-4, self.shoulder + 1), near_hand, "robe", "robe", 3.2, tone=4, palm=False)
        self.f.polygon([(hand[0] - 5, hand[1] - 2), (hand[0] - 1, hand[1] - 2), (hand[0] - 1, hand[1] + 3), (hand[0] - 4, hand[1] + 5)], "robe", 4)
        self.f.limb([hand, hand], 2.8, "skin", 4)
        cx, cy = round(crystal[0]), round(crystal[1])
        if p.name == "windup":
            self.f.dots([(cx - 6, cy - 3), (cx + 6, cy - 4), (cx - 5, cy + 4), (cx + 6, cy + 3), (cx + 3, cy - 7)], "ice", 5)
        elif p.name == "strike":
            self.f.line([(cx + 5, cy), (cx + 9, cy)], "ice", 5)
            self.f.line([(cx + 4, cy - 4), (cx + 7, cy - 7)], "ice", 4)
            self.f.line([(cx + 4, cy + 4), (cx + 7, cy + 7)], "ice", 4)


class King(Frost):
    """Martwy król: korona z sopli, futro i peleryna, płytowa zbroja i wielki runiczny miecz."""

    palette = ramps(portrait_king, skin="0a0e16 1c222e 343c4a 545e6c 7c8896 aab6c0 dce6ea")
    hip = -15
    shoulder = -26
    HEAD = """
        .......k..........
        ..k...kJk...k.....
        .kJk..kJk..kJk..k.
        .kJk.kIJIk.kJk.kJk
        .kIJkkIJIkkIJkkIJk
        .kIIJkIIIkJIIkIIk.
        ..kIIJIWIIJIIIIk..
        ..kiIIIIIIIIIIik..
        ..kiiikiiiikiiik..
        ..kSTkBBBBBBBBk...
        ..kSTkkkBBkkkBk...
        ..kSTkEekBkEekk...
        ..kSTkkkBBkkkBk...
        ..kSSkBBBkkBBk....
        ..kSSTkkBkBkBk....
        ...kSTkBkBkBkk....
        ...kkSkbBBBbk.....
        .....kkkkkkk......
    """
    BODY = """
        ..kFfFkdkFfFk...
        .kSTTSkdkSTSSk..
        kSTTSSSkSTSSSsk.
        kSTSSSTTSSSSSsk.
        kSSSRSTSSRSSssk.
        .kSSRSTSRSSssk..
        .ksSSRTSSRSssk..
        ..ksSSTSSSssk...
        ..kdsdsdsdsdk...
        ..klLLLYYLLlk...
        ..kssSdCCdssk...
        ..kSSkdCCdkSSk..
        ..kskkcCCckksk..
        ......cCck......
        .......cc.......
    """
    INK = {
        "k": ("steel", 0), "s": ("steel", 2), "S": ("steel", 4), "T": ("steel", 6), "d": ("dark", 1), "I": ("crown", 3), "i": ("crown", 2), "J": ("crown", 5), "W": ("crown", 5),
        "B": ("bone", 5), "b": ("bone", 3), "E": ("eye", 3), "e": ("eye", 4), "F": ("fur", 5), "f": ("fur", 3), "R": ("rune", 2), "l": ("leather", 1), "L": ("leather", 3),
        "Y": ("steel", 6), "c": ("cape", 1), "C": ("cape", 3),
    }

    def cape(self):
        p, x, y = self.pose, self.dx, self.dy
        blow = {"step": 3, "strike": 6}.get(p.name, 1) + p.flap
        self.f.polygon([(-7 + x, -29 + y), (4 + x, -29 + y), (5 + x * 0.5, -6), (1, -2), (-3 - blow * 0.5, -4), (-6 - blow * 0.7, -1), (-10 - blow, -4), (-13 - blow, -2), (-11 + x, -20 + y)],
                       "cape", 3, shade=lambda px, py: -1 if (px * 2 + py // 4) % 6 < 2 else 1 if px < -9 - blow * 0.4 else 0)

    def sword(self, grip, angle):
        x, y = grip
        c, s = math.cos(angle), math.sin(angle)
        along = lambda d, side=0.0: (x + c * d - s * side, y + s * d + c * side)
        self.f.limb([along(-4), along(2)], 1.8, "leather", 3)
        self.f.polygon([along(4, -2.2), along(22, -2.0), along(27, 0), along(22, 2.0), along(4, 2.2)], "crown", 3)
        self.f.polygon([along(4, -1.6), along(21, -1.4), along(25, 0), along(4, 0)], "crown", 4, outline=None)
        for d in range(6, 21, 4):
            self.f.put(*along(d, 0.4), "rune", 1)
            self.f.put(*along(d + 1, 0.4), "rune", 1)
        self.f.limb([along(3, -5), along(3, 5)], 1.8, "steel", 5)
        self.f.put(*along(3), "crown", 5)

    def draw(self):
        p, swing = self.pose, self.pose.swing
        near_hand, far_hand, angle = {
            "windup": ((-9, -32), (-5, -31), -2.45),
            "strike": ((4, -19), (8, -18), -0.1),
            "recover": ((9, -18), (6, -17), 0.65),
        }.get(p.name, ((10 - swing * 0.3, -19 + self.dy * 0), (13 - swing * 0.3, -20), -1.05))
        grip = (near_hand[0] + self.dx, near_hand[1] + self.dy)
        self.cape()
        if p.name == "windup":
            self.sword(grip, angle)
        self.arm((6, self.shoulder + 1), far_hand, "steel", "steel", 3.0, tone=3, palm=False)
        self.legs("dark", "steel", width=4.2, boot_height=8)
        for foot in (p.far, p.near):  # kolczaste nakolanniki
            self.f.limb([(foot[0] + 0.8, foot[1] - 9), (foot[0] + 1.6, foot[1] - 9)], 2.6, "steel", 5)
        self.body(self.BODY, self.INK, -7, -28)
        if p.name != "windup":
            self.sword(grip, angle)
        self.head(self.HEAD, self.INK, -8, -45)
        # Futrzany kołnierz i naramiennik na wierzchu
        self.f.polygon(self.at([(-11, -26), (-9, -30), (-4, -31), (1, -28), (-1, -26), (-4, -27), (-7, -24), (-9, -26)]), "fur", 4, shade=lambda px, py: -1 if (px + py) % 3 == 0 else 1 if (px - py) % 4 == 0 else 0)
        self.f.polygon(self.at([(5, -29), (9, -30), (12, -26), (9, -26), (7, -27)]), "fur", 4)
        self.arm((-7, self.shoulder + 2), near_hand, "steel", "steel", 3.4, tone=4, palm=False)
        self.gem(self.at([(-13, -22), (-12, -26), (-7, -28), (-3, -25), (-5, -21), (-10, -20)]), "steel", 4)
        self.f.limb([grip, grip], 3.6, "steel", 5)
        if p.name == "strike":
            self.f.line([(20, -40), (28, -36), (33, -29)], "rune", 3)
            self.f.line([(18, -43), (28, -40), (34, -33)], "rune", 2)


CHARACTERS = {
    "frost_elemental": Elemental,
    "frost_wolf": Wolf,
    "frost_goblin_eskimo": Goblin,
    "frost_witch": Witch,
    "frost_king": King,
}
