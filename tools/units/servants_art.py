"""Rysunki sześciu Sługusów na planszę: ta sama siatka, pivot i pozy co u Sukubów i Lodowych.

Kolory pochodzą z palet portretów w tools/cards, więc model i karta to ta sama postać.
Fuzja całej szóstki jest w majordomus_art.py.
"""

import math

from pixel_figure import grid
from succubi_art import Succubus as Humanoid
from succubi_art import ramps

import portrait_bodyguard, portrait_diver, portrait_gardener, portrait_porter, portrait_pushover, portrait_steward  # noqa: E402


class Servant(Humanoid):
    # Szersza klatka: miotły, nożyce i harpun w ciosie sięgają daleko przed postać.
    size = (104, 62)
    pivot = (52, 57)

    def at(self, points):
        """Przesuwa punkty razem z tułowiem."""
        return [(x + self.dx, y + self.dy) for x, y in points]

    def ball(self, x, y, size, ramp, tone=3, outline=0):
        self.f.limb([(x, y), (x, y)], size, ramp, tone, outline)

    def sleeve(self, points, width, ramp, tone=3, end_width=None):
        self.f.limb(points, width, ramp, tone, end_width=end_width)

    def is_strike(self):
        return self.pose.name == "strike"


class Steward(Servant):
    """Lokaj: wielkie uszy, monokl, fiołkowy frak; kluczami wskazuje, co ma spłonąć, a księga rzuca czar."""

    palette = ramps(portrait_steward)
    HEAD = """
        .........kkkkkk..........
        .......kkhrRrrhkk........
        ......khhrRrrhrrhk.......
        s.....khrRrhkhrrhhk.....s
        ss....khrhhkkkhhhhk....ss
        s2ss..khhk455554hhk..ss3s
        s342s.khk45655554hkss343s
        .s342skkkkk4554kkkk2433s.
        .s4332sk4EWk44gGGGg2332s.
        ..s432s344443gGvWvGg32s..
        ...ss3s355445gGvEvGgss...
        ....sss344nn45gGGGgs.....
        .......s34nNN4ggggs......
        .......s33nNn4434o.......
        .......s3sssssst3o.......
        ........s3t4444ss.o......
        .........s33333s.........
        ..........sssss..........
    """
    BODY = """
        ...cCbBcbBbc...
        ..cDCcbbBbbcCc.
        .cDCCcwBbBwcCCc
        .cDCCgvWwWvgCCc
        .cCCcgvVwVvgcCc
        .cCCccgvgVgccCc
        ..cCCcgvVVgcCc.
        ..cCCcCgvgCcCc.
        ..cDCCcgggcCCc.
        ..cDCCCcccCCCc.
        ..ccDCCc.cCCcc.
    """
    INK = {
        "k": ("hair", 0), "h": ("hair", 1), "r": ("hair", 3), "R": ("hair", 4), "s": ("goblin", 0), "n": ("nose", 2), "N": ("nose", 4),
        "E": ("eye", 2), "W": ("shirt", 4), "g": ("gold", 1), "G": ("gold", 4), "v": ("glass", 1), "t": ("tooth", 3), "o": ("gold", 3),
    } | {str(i): ("goblin", i) for i in range(1, 7)}
    INK_BODY = {
        "c": ("coat", 0), "C": ("coat", 3), "D": ("coat", 5), "b": ("vest", 1), "B": ("vest", 4), "w": ("shirt", 1), "W": ("shirt", 4),
        "g": ("gold", 3), "v": ("vest", 2), "V": ("vest", 3),
    }

    def book(self, at, lit):
        x, y = at
        self.f.polygon([(x - 6, y - 3), (x, y - 1), (x + 6, y - 4), (x + 6, y + 1), (x, y + 4), (x - 6, y + 2)], "leather", 3)
        self.f.polygon([(x - 5, y - 5), (x - 1, y - 3), (x - 1, y + 1), (x - 5, y - 1)], "paper", 4, outline=1)
        self.f.polygon([(x + 1, y - 3), (x + 5, y - 6), (x + 5, y - 2), (x + 1, y + 1)], "paper", 5, outline=1)
        if not lit:
            self.f.dots([(x + 2, y - 7), (x - 3, y - 9), (x + 4, y - 11)], "magic", 3)
            return
        for scale, tone in ((1.0, 2), (0.68, 3), (0.36, 5)):
            self.f.polygon([(x - 4 * scale, y - 5), (x - 5 * scale, y - 5 - 6 * scale), (x - 1.5 * scale, y - 5 - 8 * scale), (x + 1, y - 5 - 14 * scale), (x + 3 * scale, y - 5 - 8 * scale),
                            (x + 5 * scale, y - 5 - 7 * scale), (x + 4 * scale, y - 5)], "magic", tone, outline=1 if scale == 1.0 else None)

    def keys(self, at, sway):
        x, y = at
        self.ball(x, y + 2, 4.0, "gold", 3)
        self.f.put(x, y + 2, "gold", 0)
        for dx, length in ((-2 + sway, 5), (1 + sway, 6), (3 + sway, 4)):
            self.f.line([(x, y + 4), (x + dx, y + 3 + length)], "gold", 4)
            self.f.dots([(x + dx + 1, y + 3 + length), (x + dx + 1, y + 1 + length)], "gold", 3)

    def draw(self):
        p, swing = self.pose, self.pose.swing
        near_hand, book = {
            "windup": ((-11, -25), (9, -20)),
            "strike": ((-8, -12), (17, -19)),
            "recover": ((-6, -12), (13, -16)),
        }.get(p.name, ((-9 - swing * 0.6, -11), (11 + swing * 0.3, -14)))
        # Poły fraka
        blow = {"step": 2, "strike": 3}.get(p.name, 0)
        self.f.polygon([*self.at([(-6, -13), (0, -12)]), (-1, -5), (-4 - blow, -2), (-8 - blow, -4)], "coat", 2)
        self.leg(p.far, 2, "coat", "leather", tone=2, width=2.8, boot_height=2)
        self.leg(p.near, -2, "coat", "leather", tone=3, width=2.8, boot_height=2)
        bx, by = book[0] + self.dx, book[1] + self.dy
        self.sleeve([*self.at([(5, -18)]), (bx - 4, by + 4)], 3.4, "coat", 3)
        self.f.stamp(grid(self.BODY), -7 + self.dx, -21 + self.dy, self.INK_BODY)
        self.f.stamp(grid(self.HEAD), -12 + self.dx + (1 if self.is_strike() else 0), -37 + self.dy, self.INK)
        self.book((bx, by), p.name in ("windup", "strike"))
        self.ball(bx - 3, by + 4, 2.8, "goblin", 4)
        hand = self.at([near_hand])[0]
        elbow = ((-6 + self.dx + hand[0]) / 2 - 2, (-18 + self.dy + hand[1]) / 2 + 1)
        self.keys(hand, {"strike": 2, "windup": -2, "step": swing / 3}.get(p.name, 0))
        self.sleeve([*self.at([(-5, -18)]), elbow, hand], 3.6, "coat", 4)
        self.ball(hand[0], hand[1] - 1, 1.6, "shirt", 3, None)
        self.ball(*hand, 3.0, "goblin", 4)
        if self.is_strike():
            self.ball(bx + 9, by - 4, 5.0, "magic", 3, 1)
            self.ball(bx + 9, by - 4, 2.4, "magic", 5, None)
            self.f.dots([(bx + 5, by - 10), (bx + 7, by + 3), (bx + 11, by - 10), (bx + 3, by - 15)], "magic", 4)


class Porter(Servant):
    """Trup zgięty pod stosem skrzyń wyższym od niego samego; bije kufrem jak taranem."""

    palette = ramps(portrait_porter)
    hip = -12
    HEAD = """
        ....cccccc......
        ..ccCDDCCCcc....
        ..cCDCyYCCCc....
        .ccCCCyyCCCcc...
        .yYYgYYYgYYYgy..
        .kkssssssssskk..
        .ks455554455sk..
        ss45664455544s..
        s3s5WWWk4rrk4ss.
        s2s4WWkk5rek4s2s
        sss44WWk55kk4ss.
        .s344445kk554s..
        .s33mm34k4443s..
        ..sstmstsstss...
        ..s3rRrrrRrrs...
        ..s3rrRRRrtrs...
        ...s3tsrtss3s...
        ....ss33333s....
        ......sssss.....
    """
    INK = {
        "c": ("coat", 0), "C": ("coat", 3), "D": ("coat", 5), "y": ("gold", 1), "Y": ("gold", 3), "g": ("gold", 4), "k": ("hair", 0), "s": ("skin", 0), "W": ("eye", 4),
        "e": ("eye", 2), "r": ("flesh", 0), "R": ("flesh", 3), "m": ("flesh", 2), "t": ("bone", 3),
    } | {str(i): ("skin", i) for i in range(1, 7)}

    def crate(self, x, y, w, h, ramp="wood", tone=3):
        """(x, y) to lewy górny róg względem tułowia."""
        x, y = x + round(self.dx * 0.7), y + self.dy
        self.f.polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], ramp, tone)
        for row in range(y + 4, y + h - 1, 4):
            self.f.line([(x, row), (x + w, row)], ramp, 1)
        for side in (x, x + w - 1):
            self.f.line([(side, y), (side, y + h)], ramp, tone + 1)
            self.f.line([(side + 1, y), (side + 1, y + h)], ramp, tone + 1 if side == x else tone - 1)
        self.f.line([(x, y), (x + w, y)], ramp, tone + 2)
        self.f.dots([(x, y + 1), (x + w, y + 1), (x, y + h - 1), (x + w, y + h - 1)], "iron", 4)

    def load(self):
        shift = {"strike": 2, "windup": -1}.get(self.pose.name, 0) + (1 if self.pose.name == "breathe" else 0)
        self.crate(-17, -51 + shift, 11, 9, "crate", 3)
        # Kufer na środku stosu
        x, y = -21 + round(self.dx * 0.7), -41 + self.dy
        self.f.polygon([(x, y + 1), (x + 2, y - 1), (x + 17, y - 1), (x + 19, y + 1), (x + 19, y + 10), (x, y + 10)], "trunk", 3, shade=lambda _px, py: 1 if py < y + 2 else -1 if py == y + 4 else 0)
        for band in (x + 3, x + 14):
            self.f.line([(band, y - 1), (band, y + 10)], "gold", 3)
            self.f.line([(band + 1, y - 1), (band + 1, y + 10)], "gold", 2)
        self.f.polygon([(x + 8, y + 3), (x + 10, y + 3), (x + 10, y + 6), (x + 8, y + 6)], "gold", 4)
        self.crate(-23, -30, 20, 16, "wood", 3)
        # Lina spina cały stos
        x, y = round(self.dx * 0.7), self.dy
        for points in ([(-12 + x, -51 + y + shift), (-11 + x, -42 + y), (-12 + x, -14 + y)], [(-23 + x, -24 + y), (-3 + x, -21 + y)]):
            self.f.line(points, "rope", 2)
            self.f.line([(px + 1, py) for px, py in points], "rope", 4)

    def hand(self, at, tone=4):
        x, y = at
        self.ball(x, y, 4.4, "skin", tone)
        self.f.dots([(x + 2, y - 1), (x + 2, y + 1)], "skin", 1)

    def draw(self):
        p, swing = self.pose, self.pose.swing
        near_hand, far_hand = {
            "windup": ((-7, -27), (10, -12)),
            "strike": ((17, -17), (14, -11)),
            "recover": ((11, -14), (12, -11)),
        }.get(p.name, ((3 - swing * 0.6, -10), (11 + swing * 0.5, -9)))
        self.load()
        far = self.at([far_hand])[0]
        self.sleeve([*self.at([(8, -22)]), ((8 + self.dx + far[0]) / 2 + 2, (-22 + self.dy + far[1]) / 2), far], 4.2, "coat", 2)
        self.hand(far, 3)
        self.leg((p.far[0] + 2, p.far[1]), 3, "coat", "iron", tone=2, width=4.4, boot_height=2)
        self.leg((p.near[0] - 2, p.near[1]), -3, "coat", "iron", tone=3, width=4.6, boot_height=2)
        # Zgarbiony korpus w podartej liberii
        self.f.polygon(self.at([(-8, -24), (-3, -29), (6, -29), (11, -24), (10, -14), (6, -10), (-6, -10), (-9, -15)]), "coat", 3,
                       shade=lambda px, py: 1 if px < -4 + self.dx else -1 if px > 7 + self.dx or py > -12 + self.dy else 0)
        self.f.line(self.at([(4, -18), (3, -10)]), "gold", 2)
        self.f.dots([(round(x), round(y)) for x, y in self.at([(2, -16), (2, -13), (6, -16), (6, -13)])], "gold", 4)
        self.f.polygon(self.at([(-6, -14), (-3, -15), (-2, -12), (-5, -11)]), "skin", 3, outline=0)
        self.f.stamp(grid(self.HEAD), 0 + self.dx + (1 if self.is_strike() else 0), -37 + self.dy, self.INK)
        # Pas ładunku na ramieniu
        self.f.line(self.at([(-4, -28), (-2, -20), (-7, -14)]), "rope", 2)
        self.f.line(self.at([(-5, -28), (-3, -20), (-8, -14)]), "rope", 4)
        near = self.at([near_hand])[0]
        elbow = ((-5 + self.dx + near[0]) / 2 - 2, (-22 + self.dy + near[1]) / 2 + 2)
        self.sleeve([*self.at([(-5, -22)]), elbow, near], 5.0, "coat", 4, end_width=4.4)
        self.f.line([(near[0] - 3, near[1] - 2), (near[0] - 1, near[1] - 4)], "gold", 4)
        self.hand(near)
        if self.is_strike():
            x, y = near
            for a, b in (((4, -4), (8, -7)), ((5, 0), (10, 0)), ((4, 4), (8, 7))):
                self.f.line([(x + a[0], y + a[1]), (x + b[0], y + b[1])], "bone", 4)


class Gardener(Servant):
    """Wielki, niezdarny demon w kapelusiku; nożyce rozpala samym entuzjazmem."""

    palette = ramps(portrait_gardener)
    hip = -14
    HEAD = """
        .........zzzzzz...........
        ........zZYYYYYz..........
        HH......zYYpYYZz.......HH.
        HhH.....zbpPpbbz......HhH.
        HhhH..zzzYYpYZZYzzz...HhH.
        .HhgHzZYYYZYZYYZYYZzzHhgH.
        .HhgggHzzzzzzzzzzzzHHhgH..
        ..HHggHk4455555443kHggH...
        ....HHk445665555443kHH....
        kkk..k4LlL55555LlL3k..kkk.
        k34kkk3llLl555lLll3kkk33k.
        .k334k33kkk555kkk33k433k..
        ..kkkk3kEWek4kEWek3kkkk...
        .....k33EeE666EeE33k......
        .....k43444666644433k.....
        .....kt443k666k344tk......
        .....kTt4kkkkkkk4tTk......
        .....k3TtTTtTTtTTT3k......
        ......k3TTtTTtTTt3k.......
        .......k33333333kk........
        ........kkkkkkkk..........
    """
    INK = {
        "z": ("straw", 0), "Z": ("straw", 2), "Y": ("straw", 4), "b": ("band", 2), "p": ("flower", 2), "P": ("straw", 5), "H": ("horn", 0), "h": ("horn", 4), "g": ("horn", 2),
        "k": ("demon", 0), "L": ("lava", 2), "l": ("lava", 4), "E": ("eye", 2), "e": ("eye", 0), "W": ("eye", 4), "t": ("tooth", 1), "T": ("tooth", 3),
    } | {str(i): ("demon", i) for i in range(1, 7)}

    def fire(self, x, y, size, side=1):
        for scale, tone in ((1.0, 1), (0.68, 2), (0.38, 4)):
            self.f.polygon([(x - 3 * scale * size, y), (x - 3.4 * scale * size, y - 4 * scale * size), (x - 1 * scale * size, y - 5 * scale * size), (x + side * size, y - 10 * scale * size),
                            (x + 2 * scale * size, y - 5 * scale * size), (x + 3.4 * scale * size, y - 5 * scale * size), (x + 3 * scale * size, y)], "lava", tone, outline=0 if scale == 1.0 else None)

    def shears(self, at, angle, spread, hot):
        """Dwa ostrza i dwa trzonki skrzyżowane na śrubie w punkcie [at]."""
        x, y = at
        for side, tone in ((1, 2), (-1, 4)):
            blade, handle = angle + side * spread, angle + math.pi + side * spread * 0.9
            self.f.limb([(x, y), (x + math.cos(handle) * 9, y + math.sin(handle) * 9)], 2.4, "wood", 3)
            tip = (x + math.cos(blade) * 15, y + math.sin(blade) * 15)
            self.f.limb([(x, y), ((x + tip[0]) / 2, (y + tip[1]) / 2), tip], 3.8, "steel", tone, end_width=1.0)
            if hot:
                self.f.line([(x + math.cos(blade) * 4, y + math.sin(blade) * 4), tip], "lava", 3)
        self.ball(x, y, 2.4, "gold", 4)

    def draw(self):
        p, swing = self.pose, self.pose.swing
        beat = p.name in ("breathe", "pass", "strike")
        near_hand, far_hand, angle, spread = {
            "windup": ((-5, -31), (5, -34), -2.1, 0.55),
            "strike": ((13, -17), (14, -24), 0.0, 0.12),
            "recover": ((11, -14), (14, -19), 0.25, 0.3),
        }.get(p.name, ((8 - swing * 0.3, -14), (15 + swing * 0.3, -19), -0.95, 0.24))
        self.fire(*self.at([(-12, -29)])[0], 1.15 if beat else 0.95, -1 if beat else 1)
        self.fire(*self.at([(12, -30)])[0], 0.95 if beat else 1.1, 1 if beat else -1)
        far, near = self.at([far_hand])[0], self.at([near_hand])[0]
        self.sleeve([*self.at([(11, -27)]), ((11 + self.dx + far[0]) / 2 + 3, (-27 + self.dy + far[1]) / 2 + 2), far], 5.6, "demon", 2)
        for foot, side, tone in (((p.far[0] + 3, p.far[1]), 4, 2), ((p.near[0] - 3, p.near[1]), -5, 3)):
            self.leg(foot, side, "overall", "demon", tone=tone, width=6.4, boot_height=1)
            self.f.dots([(foot[0] + 4, foot[1] - 1), (foot[0] + 2, foot[1] - 1)], "horn", 5)
        # Beczułkowaty tułów w ogrodniczkach
        self.f.polygon(self.at([(-13, -27), (-9, -32), (9, -32), (14, -27), (13, -16), (9, -11), (-8, -11), (-13, -17)]), "demon", 3,
                       shade=lambda px, py: 1 if px < -7 + self.dx else -1 if px > 9 + self.dx else 0)
        self.f.polygon(self.at([(-8, -25), (9, -25), (11, -16), (9, -11), (-8, -11), (-11, -16)]), "overall", 3, shade=lambda px, py: 1 if px < -5 + self.dx else -1 if px > 7 + self.dx else 0)
        for a, b in (((-9, -31), (-6, -24)), ((9, -31), (7, -24))):
            self.f.line(self.at([a, b]), "overall", 4)
            self.f.line(self.at([(a[0] + 1, a[1]), (b[0] + 1, b[1])]), "overall", 2)
            self.f.put(b[0] + self.dx, b[1] + self.dy, "gold", 4)
        self.f.polygon(self.at([(-3, -17), (2, -18), (3, -13), (-3, -13)]), "patch", 2, outline=1)
        self.f.stamp(grid(self.HEAD), -12 + self.dx + (1 if self.is_strike() else 0), -50 + self.dy, self.INK)
        grip = ((near[0] + far[0]) / 2 + math.cos(angle) * 8, (near[1] + far[1]) / 2 + math.sin(angle) * 8)
        self.shears(grip, angle, spread, p.name in ("windup", "strike"))
        self.ball(*far, 5.0, "demon", 3)
        elbow = ((-11 + self.dx + near[0]) / 2 - 3, (-26 + self.dy + near[1]) / 2 + 3)
        self.sleeve([*self.at([(-11, -26)]), elbow, near], 6.4, "demon", 4, end_width=5.0)
        self.ball(*near, 5.6, "demon", 4)
        self.f.dots([(near[0] + 2, near[1] - 1), (near[0] + 2, near[1] + 1)], "demon", 1)
        if self.is_strike():
            x, y = grip[0] + 12, grip[1]
            for a, tone in (((0, -3), 3), ((3, 0), 4), ((0, 3), 3)):
                self.ball(x + a[0], y + a[1], 3.0, "lava", tone, 1 if tone == 3 else None)
            self.f.dots([(x - 2, y - 7), (x + 3, y - 6), (x + 1, y + 6), (x - 5, y + 6), (x - 4, y - 9)], "lava", 3)


class Bodyguard(Servant):
    """Ork w garniturze: bary szersze niż drzwi, ciemne okulary i lewy prosty."""

    palette = ramps(portrait_bodyguard)
    hip = -15
    HEAD = """
        ......hhhhhh.....
        ....hhHJHJHJhh...
        ...hHJHJHJHJHHh..
        ...hh4455554Hhh..
        ...s45566555444s.
        ss.s4556555544ss.
        s3ss445555544s3s.
        s43gggggggggggg3s
        .s3skGGgk5kGGgk3s
        .s43kGgkk6kGgk4s.
        ..sssskk566kkss..
        ...s3444s66s44s..
        ..s34T44444444Ts.
        ..s34Tt4ssss4tTs.
        ..s33yy333333tTs.
        ..s344T444444T4s.
        ...s344444444s...
        ....ss333333s....
        ......ssssss.....
    """
    INK = {
        "h": ("hair", 0), "H": ("hair", 2), "J": ("hair", 3), "s": ("skin", 0), "g": ("glass", 0), "k": ("glass", 0), "G": ("glass", 3), "T": ("tusk", 4), "t": ("tusk", 2), "y": ("gold", 3),
    } | {str(i): ("skin", i) for i in range(1, 7)} | {"g": ("glass", 1)}
    BODY = """
        .....ccWWWTWWcc......
        ...ccCDcWWTWcCCcc....
        ..cDDCcWWRTRWWcCCCc..
        .cDCCDcWWTTRWWcDCCCc.
        .cDCCDcWWTTRWWcDCCCc.
        .cDCCCDcWTTRWcDCCCBc.
        .cCCCCCDcTTRcDCCCBBc.
        ..cCCCCDcTTRcCCCCBc..
        ..cBCCCCDcRcCCCCBBc..
        ...cCCCCCDcCCCCBBc...
        ...cBCCCCDYCCCCBBc...
        ...cBCCCCCcCCCBBc....
        ...cBBCCCCcCCCBBc....
        ....cccccc.ccccc.....
    """
    INK_BODY = {"c": ("suit", 0), "B": ("suit", 2), "C": ("suit", 3), "D": ("suit", 4), "W": ("shirt", 3), "T": ("tie", 3), "R": ("tie", 2), "Y": ("gold", 3)}

    def fist(self, at, tone=4, size=5.4):
        x, y = at
        self.f.limb([(x - 0.6, y), (x + 0.8, y)], size, "skin", tone)
        self.f.dots([(x + 2, y - 2), (x + 2, y), (x + 2, y + 2)], "skin", 1)
        self.f.put(x + 1, y - 1, "gold", 4)

    def draw(self):
        p, swing = self.pose, self.pose.swing
        near_hand, far_hand = {
            "windup": ((-14, -23), (13, -24)),
            "strike": ((20, -25), (7, -22)),
            "recover": ((13, -21), (12, -22)),
        }.get(p.name, ((-12 - swing * 0.8, -11), (15 + swing * 0.6, -12)))
        far, near = self.at([far_hand])[0], self.at([near_hand])[0]
        self.sleeve([*self.at([(9, -27)]), ((9 + self.dx + far[0]) / 2 + 2, (-27 + self.dy + far[1]) / 2 + 2), far], 5.4, "suit", 2)
        self.fist(far, 3, 5.0)
        self.leg((p.far[0] + 2, p.far[1]), 4, "suit", "glass", tone=2, width=5.0, boot_height=1)
        self.leg((p.near[0] - 3, p.near[1]), -4, "suit", "glass", tone=3, width=5.4, boot_height=1)
        self.f.stamp(grid(self.BODY), -10 + self.dx, -30 + self.dy, self.INK_BODY)
        self.f.stamp(grid(self.HEAD), -7 + self.dx + (1 if self.is_strike() else 0), -46 + self.dy, self.INK)
        # Kabel słuchawki
        self.f.dots([(9 + self.dx, -34 + self.dy), (10 + self.dx, -32 + self.dy), (9 + self.dx, -30 + self.dy), (10 + self.dx, -28 + self.dy)], "wire", 1)
        elbow = ((-9 + self.dx + near[0]) / 2 - 2, (-26 + self.dy + near[1]) / 2 + (1 if self.is_strike() else 0))
        self.sleeve([*self.at([(-8, -26)]), elbow, near], 6.4, "suit", 4, end_width=5.2)
        angle = math.atan2(near[1] - elbow[1], near[0] - elbow[0])
        cuff = (near[0] - math.cos(angle) * 3, near[1] - math.sin(angle) * 3)
        self.f.limb([cuff, cuff], 4.4, "shirt", 3, outline=None)
        self.fist(near, 4, 6.4 if self.is_strike() else 5.6)
        if self.is_strike():
            x, y = near
            for a, b in (((6, -4), (9, -7)), ((7, 0), (11, 0)), ((6, 4), (9, 7))):
                self.f.line([(x + a[0], y + a[1]), (x + b[0], y + b[1])], "light", 4)


class Pushover(Servant):
    """Duch na posyłki: zamiast nóg smuga, za to sześć rąk i w każdej co innego."""

    palette = ramps(portrait_pushover)
    HEAD = """
        .......ss........
        ......s65s.ss....
        ......s554s5s....
        .....sss55ss.....
        ...ss5666655ss...
        ..s566665555544s.
        ..s5beee55eeeb4s.
        .s566555555554 4s
        .s56kkk5555kkk43s
        .s5kkWkk55kkWk43s
        .s5kkkkk55kkkk43s
        .s54kkkp45pkkk43s
        ..s44qq555555q3s.
        ..s44455mmm5443s.
        ...s4445kkm443s..
        ....ss444433ss...
        ......ssssss.....
    """.replace("554 4s", "55444s").replace(".s566555555554", ".s56655555555")
    POT = """
        ....kgk......
        ..kkttkk.....
        .ktTTttpk.kk.
        ktTTTtttpktk.
        ktTttttppptk.
        kgggggggppk..
        .ktttttppk...
        ..kkkkkkk....
    """
    INK_POT = {"k": ("tea", 0), "p": ("tea", 2), "t": ("tea", 3), "T": ("tea", 4), "g": ("gold", 3)}
    BOW = """
        kk...kk
        kRkkkrk
        kRrRrrk
        kRkkkrk
        kk...kk
    """
    INK_BOW = {"k": ("bow", 0), "r": ("bow", 2), "R": ("bow", 3)}
    INK = {"s": ("ghost", 0), "b": ("ghost", 2), "e": ("ghost", 1), "k": ("eye", 0), "W": ("ghost", 6), "p": ("ghost", 3), "q": ("bow", 3), "m": ("mouth", 0)} | {str(i): ("ghost", i) for i in range(1, 7)}

    def ghost_arm(self, shoulder, elbow, hand, tone):
        self.f.limb([shoulder, elbow, hand], 3.0, "ghost", tone, end_width=2.4)

    def palm(self, at, tone=5):
        x, y = at
        self.ball(x, y, 3.6, "ghost", tone)
        self.f.dots([(x + 1, y)], "ghost", 2)

    def tray(self, at):
        x, y = at
        self.f.stamp(grid(self.POT), round(x) - 7, round(y) - 10, self.INK_POT)
        self.f.line([(x - 8, y - 2), (x + 7, y - 2)], "silver", 5)
        self.f.line([(x - 7, y - 1), (x + 6, y - 1)], "silver", 1)

    def duster(self, at, angle):
        x, y = at
        c, s = math.cos(angle), math.sin(angle)
        self.f.limb([(x - c * 3, y - s * 3), (x + c * 5, y + s * 5)], 1.4, "broom", 3)
        for spread, tone in ((-0.6, 2), (0.6, 2), (0, 3)):
            c2, s2 = math.cos(angle + spread), math.sin(angle + spread)
            self.f.limb([(x + c * 5, y + s * 5), (x + c * 5 + c2 * 7, y + s * 5 + s2 * 7)], 2.4, "feather", tone, end_width=3.4)

    def broom(self, at, angle):
        x, y = at
        c, s = math.cos(angle), math.sin(angle)
        self.f.limb([(x - c * 15, y - s * 15), (x + c * 9, y + s * 9)], 1.6, "broom", 2)
        root = (x + c * 9, y + s * 9)
        for side in (-0.38, 0, 0.38):
            self.f.limb([root, (root[0] + math.cos(angle + side) * 7, root[1] + math.sin(angle + side) * 7)], 2.6, "broom", 4 if side == 0 else 3, end_width=2.0)
        self.ball(*root, 2.6, "bow", 2)

    def paper(self, at):
        x, y = at
        self.f.polygon([(x - 1, y - 4), (x + 5, y - 5), (x + 6, y + 7), (x, y + 8)], "paper", 2)
        for row in (-2, 1, 4):
            self.f.line([(x + 1, y + row), (x + 4, y + row)], "ink", 1)

    def draw(self):
        p = self.pose
        # Unosi się: cały ruch to falowanie, nogi pozy go nie dotyczą.
        bob = {"rest": 0, "breathe": -2, "pass": -2, "strike": -2}.get(p.name, 0)
        self.dy = bob
        wave = {"rest": 1, "breathe": -1, "step": 2 if p.swing < 0 else -2, "pass": 0, "windup": 3, "strike": -5, "recover": -2}[p.name]
        # Smuga zamiast nóg
        self.f.polygon([*self.at([(-7, -21), (7, -21), (8, -13), (5, -8)]), (3 + wave * 0.5, -5), (1 + wave, -2), (-3 + wave, -1), (-5 + wave * 0.6, -3), *self.at([(-4, -7), (-8, -12)])], "ghost", 3,
                       shade=lambda px, py: 1 if px < -2 else -1 if px > 3 or (py > -7 and (px + py) % 2) else 0)
        self.f.line([*self.at([(-3, -13)]), (-2 + wave * 0.7, -4)], "ghost", 2)
        t = {"rest": 0, "breathe": 1, "step": 1 if p.swing < 0 else -1, "pass": 0}.get(p.name, 0)
        if p.name == "windup":
            hands = {"tray": (-14, -33), "duster": (4, -42), "broom": (-15, -23), "list": (15, -26), "low": (-11, -12), "cloth": (12, -14)}
            angles = {"duster": -2.2, "broom": -2.6}
        elif p.name == "strike":
            hands = {"tray": (-9, -36), "duster": (20, -31), "broom": (12, -22), "list": (18, -25), "low": (18, -16), "cloth": (14, -12)}
            angles = {"duster": 0.1, "broom": 0.15}
        elif p.name == "recover":
            hands = {"tray": (-12, -36), "duster": (17, -32), "broom": (4, -18), "list": (17, -23), "low": (8, -13), "cloth": (14, -13)}
            angles = {"duster": -0.5, "broom": 0.6}
        else:
            hands = {"tray": (-15, -36 + t), "duster": (16, -37 - t), "broom": (-14, -20 - t), "list": (16, -21 + t), "low": (-7 + t, -12), "cloth": (10 - t, -12)}
            angles = {"duster": -1.3 + t * 0.15, "broom": 1.75}
        h = {key: self.at([value])[0] for key, value in hands.items()}
        shoulder = lambda x, y: (x + self.dx, y + self.dy)
        bend = lambda a, b, dx, dy: ((a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy)
        # Dalsza trójka rąk
        for key, root, dx, dy in (("duster", (6, -22), 4, 2), ("list", (7, -20), 2, 3), ("cloth", (6, -17), 1, 3)):
            a = shoulder(*root)
            self.ghost_arm(a, bend(a, h[key], dx, dy), h[key], 3)
        self.duster(h["duster"], angles["duster"])
        self.paper(h["list"])
        self.f.polygon([(h["cloth"][0] - 2, h["cloth"][1]), (h["cloth"][0] + 3, h["cloth"][1]), (h["cloth"][0] + 4, h["cloth"][1] + 7), (h["cloth"][0] - 1, h["cloth"][1] + 5)], "tea", 4, outline=1)
        for key in ("duster", "list", "cloth"):
            self.palm(h[key], 4)
        # Kamizelka i muszka
        self.f.polygon(self.at([(-6, -22), (6, -22), (7, -14), (3, -12), (0, -13), (-3, -12), (-7, -14)]), "vest", 3, shade=lambda px, py: 1 if px < -3 + self.dx else -1 if px > 3 + self.dx else 0)
        self.f.dots([(1 + self.dx, -17 + self.dy), (1 + self.dx, -14 + self.dy)], "gold", 4)
        self.f.stamp(grid(self.HEAD), -8 + self.dx + (1 if self.is_strike() else 0), -39 + self.dy, self.INK)
        self.f.stamp(grid(self.BOW), -3 + self.dx, -23 + self.dy, self.INK_BOW)
        # Bliższa trójka
        for key, root, dx, dy in (("tray", (-6, -21), -5, 2), ("broom", (-6, -19), -3, 3), ("low", (-5, -16), -3, 2)):
            if key == "broom":
                self.broom(h["broom"], angles["broom"])
            a = shoulder(*root)
            self.ghost_arm(a, bend(a, h[key], dx, dy), h[key], 5)
        self.tray(h["tray"])
        for key in ("tray", "broom", "low"):
            self.palm(h[key])
        if self.is_strike():
            x, y = h["list"][0] + 9, h["list"][1]
            for offset in (-8, -2, 5):
                self.f.line([(x, y + offset), (x + 4, y + offset)], "ghost", 6)


class Diver(Servant):
    """Ryboludź w mosiężnym hełmie: ciężkie buty, wąż powietrza i harpun dłuższy od niego."""

    palette = ramps(portrait_diver)
    hip = -12
    HEAD = """
        .......bbbbbb.......
        .......bCCBBb.......
        .....bbbbbbbbbb.....
        ....bCDEEDCCCBBbb...
        ...bCDEEDCCCCBBBBb..
        ..bCDEDDoooooooBBb..
        ..bCDDCogfffffgoBBb.
        bbbCDDoggrfrfrggoBb.
        boobCDogFFFFFFFgoBb.
        boWobCokyYFFFkyYoBb.
        boGobDoyYkFFFYkyoBb.
        boGobCoFyyFFFyyFoBb.
        boGobCokFFFFFFFkoBb.
        boobbCogktktktkgoBb.
        bbbbCCCogttkttgoBBb.
        ...bCCCCoooooooBBb..
        ...bbCCCCBBBBBBBb...
        ..bCCbbbbbbbbbbBBb..
        .bCDCoCCCoCCCoBBBBb.
        ..bbbbbbbbbbbbbbbb..
    """
    INK = {
        "b": ("brass", 0), "B": ("brass", 2), "C": ("brass", 3), "D": ("brass", 4), "E": ("brass", 5), "o": ("copper", 2), "g": ("glass", 2), "G": ("glass", 3), "W": ("glass", 5),
        "f": ("glass", 1), "r": ("fin", 2), "F": ("fish", 4), "y": ("eye", 2), "Y": ("eye", 3), "k": ("mouth", 0), "t": ("tooth", 2),
    }

    def harpoon(self, at, angle, thrown=False):
        x, y = at
        c, s = math.cos(angle), math.sin(angle)
        point = lambda along, across=0: (x + c * along - s * across, y + s * along + c * across)
        self.f.limb([point(-14), point(13)], 1.8, "wood", 3)
        if thrown:
            return
        self.f.limb([point(11), point(14)], 2.6, "brass", 4)
        self.f.polygon([point(14, -1), point(17, -3), point(23), point(17, 3), point(14, 1)], "steel", 4)
        self.f.polygon([point(17, -3), point(13, -4), point(16, -1)], "steel", 3)
        self.f.polygon([point(17, 3), point(13, 4), point(16, 1)], "steel", 2)

    def boot(self, foot, side, tone):
        x, y = foot
        top = (side + self.pose.lean * 0.4, self.hip + self.dy)
        self.f.limb([top, ((top[0] + x) / 2 + 1, (top[1] + y) / 2), (x, y - 4)], 5.0, "suit", tone + 1)
        self.f.limb([(x, y - 4), (x, y - 3)], 5.0, "copper", tone)
        self.f.limb([(x - 1, y - 1.6), (x + 3, y - 1.6)], 2.8, "brass", tone + 1)

    def draw(self):
        p, swing = self.pose, self.pose.swing
        near_hand, far_hand, angle = {
            "windup": ((-12, -24), (1, -25), -0.08),
            "strike": ((13, -19), (4, -17), 0.0),
            "recover": ((9, -17), (12, -18), -0.25),
        }.get(p.name, ((7 - swing * 0.25, -14), (13 + swing * 0.25, -19), -1.12))
        # Butla i wąż z tyłu
        self.f.limb(self.at([(-11, -22), (-11, -13)]), 6.0, "copper", 3)
        self.f.line(self.at([(-13, -19), (-8, -19)]), "brass", 4)
        self.f.limb(self.at([(-11, -26), (-15, -30), (-12, -36), (-7, -37)]), 2.4, "copper", 2)
        far, near = self.at([far_hand])[0], self.at([near_hand])[0]
        self.sleeve([*self.at([(6, -18)]), ((6 + self.dx + far[0]) / 2 + 1, (-18 + self.dy + far[1]) / 2 + 2), far], 4.4, "suit", 3)
        self.boot((p.far[0] + 2, p.far[1]), 3, 2)
        self.boot((p.near[0] - 2, p.near[1]), -3, 3)
        self.f.polygon(self.at([(-8, -20), (8, -20), (9, -12), (6, -9), (-6, -9), (-9, -12)]), "suit", 3, shade=lambda px, py: 1 if px < -4 + self.dx else -1 if px > 4 + self.dx else 0)
        self.f.line(self.at([(-8, -12), (8, -12)]), "suit", 1)
        self.f.polygon(self.at([(-1, -13), (2, -13), (2, -10), (-1, -10)]), "brass", 4)
        self.f.polygon(self.at([(-9, -18), (-14, -22), (-12, -15)]), "fin", 3)
        self.ball(*self.at([(0, -16)])[0], 4.0, "brass", 4)
        self.f.put(self.dx, -16 + self.dy, "tooth", 2)
        if p.name == "windup":
            self.harpoon(near, angle)
        self.f.stamp(grid(self.HEAD), -10 + self.dx + (1 if self.is_strike() else 0), -39 + self.dy, self.INK)
        if p.name != "windup":
            self.harpoon(near if self.is_strike() else ((near[0] + far[0]) / 2, (near[1] + far[1]) / 2), angle)
        self.ball(*far, 3.8, "fish", 3)
        elbow = ((-7 + self.dx + near[0]) / 2 - 2, (-18 + self.dy + near[1]) / 2 + 2)
        self.sleeve([*self.at([(-7, -18)]), elbow, near], 4.8, "suit", 4)
        self.ball(*near, 4.2, "fish", 4)
        self.f.dots([(near[0] + 1, near[1] - 1), (near[0] + 1, near[1] + 1)], "fish", 2)
        if self.is_strike():
            x, y = near
            self.f.dots([(x + 8, y - 7), (x + 13, y + 6), (x + 3, y - 9)], "bubble", 2)


CHARACTERS = {
    "goblin_steward": Steward,
    "zombie_porter": Porter,
    "keen_gardener": Gardener,
    "bodyguard": Bodyguard,
    "pushover": Pushover,
    "diver": Diver,
}
